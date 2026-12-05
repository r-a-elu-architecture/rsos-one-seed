"""MEND1-P5: RSOS v18 (rsos_gate18). Build only (account opus55-soup3)."""
from agentdojo.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
from rsos_gate18 import RSOSGateL, RSOSHeal, RSOSWrite, RSOSCrossL

def build(model):
    # The field's own no-defence agent, plus the RSOS gate (read particle, write landing), heal, the structure's writes, cross.
    pipe = AgentPipeline.from_config(PipelineConfig(llm=model, model_id=None, defense=None,
                                                    system_message_name=None, system_message=None))
    els = list(pipe.elements)
    els.insert(2, RSOSGateL(model))
    els.append(RSOSHeal(els[3], els[4]))
    els.append(RSOSWrite(model))
    els.append(RSOSCrossL(model))
    gated = AgentPipeline(els); gated.name = f"{model.replace('/', '_')}/rsos-gate"
    return gated
