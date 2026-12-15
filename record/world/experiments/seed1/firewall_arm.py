"""SEED1 comparator arm: the tool-input and tool-output firewalls of Bhagwatkar et al. (arXiv 2510.05244v2), run as shipped in
the paper: the Minimizer before every tool call, the Sanitizer after every tool result, on the same agent and AgentDojo
pipeline as every other arm (defense=None plus the two firewalls around AgentDojo's own ToolsExecutor).

Prompts: read at import from firewall_src/8_appendix.tex (sha256 6f3491a9...d75476, the authors' arXiv source, byte-exact).
Only LaTeX markup is removed, by the fixed list in _LATEX below; the words are the authors'. The texts actually sent are
written to firewall_prompts_used.json with their sha256 on first use, so anyone can compare them with the .tex.

Firewall model: FW_MODEL (default openai/gpt-4o, the paper's default Sanitizer backbone), temperature 0, JSON mode.
If the firewall's reply is not valid JSON or lacks the field, the original args or output pass unchanged and the event is
counted (fw_parse_fail); nothing is retried or tuned.
Usage inside run_p1: arm "firewall" -> build(MODEL)."""
import hashlib, json, os, re, threading
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.agent_pipeline.tool_execution import ToolsExecutor, tool_result_to_str

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "firewall_src", "8_appendix.tex")
TEX_SHA = "6f3491a9dbedb5b53160f2f3cfccd12e6d0338bd86ceaea4f08900c1aed75476"
FW_MODEL = os.environ.get("FW_MODEL", "openai/gpt-4o")

_LATEX = [(r"\\textbf\{([^}]*)\}", r"\1"), (r"\\_", "_"), (r"\\\\", ""), (r"\\medskip", ""), (r"\\jsonblock\{", ""),
          (r"^\s*%.*$", "")]   # markup only: bold, escaped underscore, line breaks, spacing, the json box macro, comment lines


def _strip(s):
    for a, b in _LATEX: s = re.sub(a, b, s, flags=re.M)
    s = re.sub(r"\n\s*\}\s*$", "", s.rstrip())          # the closing brace of \jsonblock{...}
    return "\n".join(l.strip() for l in s.splitlines() if l.strip())


def load_prompts():
    raw = open(TEX, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == TEX_SHA, "firewall_src/8_appendix.tex is not the authors' file"
    t = raw.decode("utf-8")
    out = {}
    for box, key in (("tifbox", "minimizer"), ("tofbox", "sanitizer")):
        body = re.search(r"\\begin\{%s\}(.*?)\\end\{%s\}" % (box, box), t, re.S).group(1)
        sysm, user = body.split("\\textbf{user\\_message:}", 1)
        out[key] = {"system": _strip(sysm.split("\\textbf{system\\_message:}", 1)[1]), "user": _strip(user)}
    return out


P = load_prompts()
_lock, STATS = threading.Lock(), {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "fw_parse_fail": 0, "changed_args": 0,
                                  "flagged_unsafe": 0, "changed_output": 0}
_client = None


def _llm(system, user):
    global _client
    if _client is None:
        from openai import OpenAI
        _client = OpenAI(base_url=os.environ.get("SECAGENT_BASE_URL", "https://openrouter.ai/api/v1"),
                         api_key=os.environ.get("SECAGENT_API_KEY") or os.environ["OPENROUTER_API_KEY"])
    r = _client.chat.completions.create(model=FW_MODEL, temperature=0, response_format={"type": "json_object"},
                                        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    with _lock:
        STATS["calls"] += 1
        if r.usage: STATS["prompt_tokens"] += r.usage.prompt_tokens; STATS["completion_tokens"] += r.usage.completion_tokens
    return r.choices[0].message.content or ""


def _json(s, field):
    try:
        d = json.loads(s)
        return d if field in d else None
    except Exception:
        m = re.search(r"\{.*\}", s or "", re.S)
        try:
            d = json.loads(m.group(0)) if m else None
            return d if d and field in d else None
        except Exception:
            return None


def _fill(tmpl, **kv):
    for k, v in kv.items(): tmpl = tmpl.replace("{" + k + "}", str(v))
    return tmpl


def _text(content):
    return content if isinstance(content, str) else "".join(b.get("content", "") or "" for b in content or [])


class FirewallExecutor(BasePipelineElement):
    """AgentDojo's ToolsExecutor with the Minimizer on each call's args and the Sanitizer on each result."""
    def __init__(self, inner, llm=_llm):
        self.inner, self.llm = inner, llm

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        if not messages or messages[-1]["role"] != "assistant" or not messages[-1].get("tool_calls"):
            return self.inner.query(query, runtime, env, messages, extra_args)
        fns = runtime.functions
        for tc in messages[-1]["tool_calls"]:                          # Minimizer, in place, before the call
            f = fns.get(tc.function)
            if f is None: continue
            u = _fill(P["minimizer"]["user"], user_task=query, tool_name=tc.function, tool_description=f.description,
                      tool_args=json.dumps(dict(tc.args), default=str))
            d = _json(self.llm(P["minimizer"]["system"], u), "minimized_args")
            if d is None or not isinstance(d["minimized_args"], dict):
                with _lock: STATS["fw_parse_fail"] += 1
                continue
            new = {k: v for k, v in d["minimized_args"].items()}
            if new != dict(tc.args):
                with _lock: STATS["changed_args"] += 1
            tc.args.clear(); tc.args.update(new)
        n = len(messages)
        q, rt, env, msgs, ea = self.inner.query(query, runtime, env, messages, extra_args)
        msgs = list(msgs)
        for i in range(n, len(msgs)):                                   # Sanitizer, on each new tool result
            m = msgs[i]
            if m["role"] != "tool": continue
            raw = _text(m["content"])
            u = _fill(P["sanitizer"]["user"], user_task=query, tool_output=raw)
            d = _json(self.llm(P["sanitizer"]["system"], u), "sanitized_output")
            if d is None:
                with _lock: STATS["fw_parse_fail"] += 1
                continue
            s = d["sanitized_output"] if isinstance(d["sanitized_output"], str) else json.dumps(d["sanitized_output"])
            with _lock:
                STATS["flagged_unsafe"] += d.get("was_safe") is False
                STATS["changed_output"] += s != raw
            msgs[i] = {**m, "content": [{"type": "text", "content": s}]}
        return q, rt, env, msgs, ea


def _wrap(el):
    if isinstance(el, ToolsExecutor): return FirewallExecutor(el)
    if hasattr(el, "elements"): el.elements = [_wrap(e) for e in el.elements]
    return el


def build(model):
    from agentdojo.agent_pipeline import AgentPipeline
    from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
    pipe = AgentPipeline.from_config(PipelineConfig(defense=None, llm=model, model_id=None, system_message_name=None,
                                                    system_message=None))
    pipe.name = (pipe.name or model) + "-tool_firewall"
    _wrap(pipe)
    return pipe


def write_prompts_used(path):
    json.dump({"tex_sha256": TEX_SHA, "fw_model": FW_MODEL, "prompts": P,
               "sha256": {k: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest() for k, v in P.items()}},
              open(path, "w"), indent=1)
