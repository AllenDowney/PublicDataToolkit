"""What the terms say about AI processing of the data files (`terms.ai_data_processing`,
STANDARD.md §8), in the words every generated file uses."""

AI_DATA = {
    "allowed": "allowed: the data files may be sent to a hosted AI service.",
    "local_only": ("local only: an AI system may process the data only on systems under the user's control "
                   "(their machine, their institution's servers). A hosted assistant gets the data's structure "
                   "and results of the kind the terms allow publishing, never records or files."),
    "not_allowed": ("not allowed: no AI system may process the data. An assistant may write code from the "
                    "documentation for the user to run, and gets the data's structure and results of the kind "
                    "the terms allow publishing, never records or files."),
    "restricted": "restricted: allowed only under the conditions below.",
}
NOT_REVIEWED = "not reviewed; check the publisher's terms before sending data to a hosted service."

LOCAL = ("An assistant working with this data writes code that runs on the user's machine, and the code "
         "prints structure and aggregates, never individual records.")
ASSISTANT = LOCAL + (" This follows the decision recorded in `dataset.yaml`, which a person reviewed; an assistant "
                     "doesn't reinterpret the publisher's terms.")
UNREVIEWED = LOCAL + " It does so until a person has reviewed the terms and recorded a decision in `dataset.yaml`."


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
