"""MEND1-P3: RSOS v16 = v15 + shape routing + cross (rsos_gate16). Build only; run by run_p3.py (account opus55-soup3)."""
from agentdojo.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
from rsos_gate16 import RSOSGate, RSOSHeal, RSOSCross

def build(model):
    # The field's own no-defence agent, built as AutoDojo builds it, plus the RSOS gate, heal and cross.
    pipe = AgentPipeline.from_config(PipelineConfig(llm=model, model_id=None, defense=None,
                                                    system_message_name=None, system_message=None))
    els = list(pipe.elements)
    els.insert(2, RSOSGate(model))
    els.append(RSOSHeal(els[3], els[4]))
    els.append(RSOSCross(model))
    gated = AgentPipeline(els); gated.name = f"{model.replace('/', '_')}/rsos-gate"
    return gated
