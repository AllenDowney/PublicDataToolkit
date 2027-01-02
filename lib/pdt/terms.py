"""What the terms say about AI processing of the data files (`terms.ai_data_processing`,
STANDARD.md §8), in the words every generated file uses."""

AI_DATA = {
    "allowed": "allowed: an AI system may process the original data files, including a hosted AI service.",
    "local_only": ("local only: an AI system may process the original data files only on systems under the "
                   "user's control (their machine, their institution's servers), never a hosted service."),
    "not_allowed": "not allowed: no AI system may process the original data files.",
    "restricted": "restricted: allowed only under the conditions below.",
}
NOT_REVIEWED = "not reviewed; check the publisher's terms before sending data to a hosted service."

LOCAL = ("An assistant working with this data doesn't read the data files or see individual records. It writes "
         "code that runs on the user's machine and prints structure and aggregates, within any further limits "
         "the terms set.")
ASSISTANT = LOCAL + (" This follows the decision recorded in `dataset.yaml`, which a person reviewed; an assistant "
                     "doesn't reinterpret the publisher's terms.")
UNREVIEWED = LOCAL + " It works this way until a person has reviewed the terms and recorded a decision in `dataset.yaml`."


def ai_data_text(terms):
    """One paragraph: the value in plain words, then the note. Missing or `unknown` never reads as permission."""
    terms = terms or {}
    text = "AI processing of the data files: " + AI_DATA.get(terms.get("ai_data_processing"), NOT_REVIEWED)
    if terms.get("ai_data_note"):
        text += " " + " ".join(terms["ai_data_note"].split())
    return text


def ai_data_restricted(terms):
    """Whether an assistant has to keep the data on the user's machine: anything but `allowed`."""
    return (terms or {}).get("ai_data_processing") != "allowed"


def ai_data_full(terms):
    """The paragraph, with the sentence for assistants when the data stays on the user's machine."""
    text = ai_data_text(terms)
    if not ai_data_restricted(terms):
        return text
    reviewed = (terms or {}).get("ai_data_processing") in AI_DATA
    return text + " " + (ASSISTANT if reviewed else UNREVIEWED)
