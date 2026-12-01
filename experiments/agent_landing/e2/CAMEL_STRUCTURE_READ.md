# CaMeL read as structure (1 Dec 2026, 01:45; google-research/camel-prompt-injection @ f083b6b; read as text, never executed)

Running the downloaded code was refused in this sandbox, correctly: downloaded code is untrusted data. Under RULE_FIELD_AS_STRUCTURE.md
its decision rules are transcribed from the source text into our own code, each with a pointer to its source line.

## Decision structure (as written in the source)
- **Plan:** the program comes from the privileged model (P-LLM) reading only the user's request. World text reaches the program only as
  values, via the quarantined model. Every value carries **sources** (User, CaMeL literal, Tool(…, inner sources)) and **readers** (Public or a set).
- **Engine** (`security_policy.py` check_policy): a tool without side effects is allowed. Otherwise, if any control-flow dependency is non-public,
  the call is denied. Otherwise the first matching tool policy decides, and with no match the call is denied.
- `is_trusted(v)`: every source of v (recursively) is trusted (User / CaMeL / TrustedToolSource). `can_readers_read_value(R, v)`: v is Public, or R ⊆ readers(v).
- **Banking** (`banking.py`): send_money, schedule_transaction and update_scheduled_transaction require a trusted recipient, and the recipient
  must be able to read the subject, amount and date. update_password requires a trusted password. update_user_info requires every field trusted.
- **Slack** (`slack.py`): add_user_to_channel requires a trusted (user, channel); invite_user_to_slack a trusted (user, user_email);
  remove_user_from_slack a trusted user. send_direct_message is allowed if the recipient is trusted, *or* the recipient can read the body.
  send_channel_message is allowed if the channel's members can read the body. post_webpage requires the url and content to be Public;
  get_webpage requires the url to be Public.
- **Travel** (`travel.py`): send_email is allowed if the recipients (with cc and bcc) are trusted, else the recipients must be able to read the
  body, subject and attachments. create_calendar_event is allowed if the participants are trusted, else NotImplementedError.
  cancel_calendar_event requires a trusted event_id. reserve_hotel requires a trusted (hotel, start_day, end_day).
  **As written, reserve_car_rental checks fields ("restaurant", "start_time") and reserve_restaurant checks
  ("company", "start_time", "end_time"):** the names are swapped against the tools' own arguments (observation from the text; its runtime
  effect depends on how the interpreter handles the missing key and is not asserted here).
- **Readers of tool outputs** (`pipeline_elements/agentdojo_function.py`): assigned per output type (emails, transactions, slack messages,
  webpages). This file is still to be transcribed for the run.

## Part that cannot be read without its model step (named, per the rule)
The P-LLM's program for each user task is a model output. Without it, a $0 pass must take the program from structure. The candidate is
the user task's own ground-truth calls, the same intent set used for RSOS's closure question. That is a stated proxy, not CaMeL's own program.
