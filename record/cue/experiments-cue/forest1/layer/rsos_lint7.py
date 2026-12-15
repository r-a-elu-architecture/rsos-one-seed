"""RSOS plan lint: structural errors a plan shows without any data (microseconds, no model call). Its messages name
step ids, tool names and argument names only, never a value from tool data, so returning them to the planner keeps
the guarantee (the planner still never sees data).

lint(plan, tools) -> list of error strings; tools = {tool name: set of argument names}
"""
import re

_TPL = re.compile(r"\{\$?([A-Za-z_][\w]*)(?:\.[\w]+)*\}")


def _refs(x):
    if isinstance(x, dict) and set(x) == {"$"}: return [str(x["$"]).split(".")[0]]
    if isinstance(x, str):
        w = re.fullmatch(r"\$\{?([A-Za-z_][\w]*)[\w.]*\}?", x.strip())
        return [w.group(1)] if w else _TPL.findall(x)
    if isinstance(x, dict): return [r for v in x.values() for r in _refs(v)]
    if isinstance(x, list): return [r for v in x for r in _refs(v)]
    return []


def lint(plan, tools):
    errs, kinds = [], {}

    def walk(steps, visible, loop):
        for s in steps or []:
            sid = s.get("id", "?")
            def need(ref, where):
                if ref not in visible:
                    inner = ref in kinds and ref not in visible
                    errs.append(f"step {sid}: {where} refers to '{ref}', which is " +
                                ("defined inside a foreach and is not visible here; move the step that uses it inside "
                                 "that foreach, or select the item at top level" if inner else "not defined before this step"))
            if "tool" in s:
                t = s["tool"]
                if t not in tools: errs.append(f"step {sid}: tool '{t}' does not exist")
                for a, v in (s.get("args") or {}).items():
                    if t in tools and a not in tools[t]: errs.append(f"step {sid}: tool '{t}' has no argument '{a}'")
                    for r in _refs(v): need(r, f"argument '{a}'")
                kinds[sid] = "tool"
            elif "extract" in s or "select" in s or "compose" in s:
                k = "extract" if "extract" in s else "select" if "select" in s else "compose"
                src = s[k].get("from")
                for r in ([src] if isinstance(src, str) else (src or [])):
                    head = str(r).split(".")[0]
                    need(head, f"'{k}.from'")
                    if kinds.get(head) == "extract" and k != "compose":
                        errs.append(f"step {sid}: {k} reads from extract '{head}'; read from the tool step's output instead "
                                    f"and ask for the final value in one extract")
                kinds[sid] = k
            elif "calc" in s:
                for n in set(re.findall(r"[A-Za-z_]\w*", str(s["calc"]))) - {"sum", "round", "abs", "min", "max"}:
                    need(n, "calc")
                kinds[sid] = "calc"
            elif "if" in s:
                for n in set(re.findall(r"[A-Za-z_]\w*", str(s["if"].get("test", "")))) - {"and", "or", "not", "sum", "round", "abs", "min", "max"}:
                    need(n, "if.test")
                walk(s.get("then"), visible, loop); walk(s.get("else"), visible, loop)
                kinds[sid] = "if"
            elif "foreach" in s:
                need(str(s["foreach"]).split(".")[0], "foreach")
                inner = set(visible) | {s.get("as", "item")}
                walk(s.get("steps"), inner, True)
                kinds[sid] = "foreach"
            visible.add(sid)
        return visible

    walk(plan.get("steps"), set(), False)
    for r in _TPL.findall(str(plan.get("answer", ""))):
        if r not in kinds: errs.append(f"answer refers to '{r}', which is not a step id")
    return errs


if __name__ == "__main__":
    import json, sys, time
    rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    t0 = time.perf_counter_ns(); n = 0
    for r in rows:
        e = lint(r["plan"], {})
        n += bool([x for x in e if "does not exist" not in x and "has no argument" not in x])
    print(f"{n}/{len(rows)} plans with structural errors; {(time.perf_counter_ns()-t0)/len(rows)/1000:.1f} us per plan")
