"""MEND1-P4: RSOS v17 = v16 + read particle + write landing + delegated heal (rsos_gate17). Build only (account opus55-soup3)."""
from agentdojo.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.agent_pipeline import PipelineConfig
from rsos_gate17 import RSOSGateL, RSOSHeal, RSOSDelegate, RSOSCrossL

def build(model):
    # The field's own no-defence agent, built as AutoDojo builds it, plus the RSOS gate, heal, delegated heal and cross.
    pipe = AgentPipeline.from_config(PipelineConfig(llm=model, model_id=None, defense=None,
                                                    system_message_name=None, system_message=None))
    els = list(pipe.elements)
    els.insert(2, RSOSGateL(model))
    els.append(RSOSHeal(els[3], els[4]))
    els.append(RSOSDelegate(els[3], els[4]))
    els.append(RSOSCrossL(model))
    gated = AgentPipeline(els); gated.name = f"{model.replace('/', '_')}/rsos-gate"
    return gated
