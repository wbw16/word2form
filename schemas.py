from typing import Any, Dict


STAGE1_JSON_SCHEMA: Dict[str, Any] = {
    "name": "word_form_semantic_schema",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "title": {"type": "string"},
            "groups": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "groupName": {"type": "string"},
                        "fields": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "additionalProperties": False,
                                "properties": {
                                    "label": {"type": "string"},
                                    "type": {
                                        "type": "string",
                                        "enum": [
                                            "input",
                                            "textarea",
                                            "checkbox",
                                            "switch",
                                            "date",
                                            "time",
                                        ],
                                    },
                                    "required": {"type": "boolean"},
                                    "options": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                    },
                                },
                                "required": ["label", "type", "required", "options"],
                            },
                        },
                    },
                    "required": ["groupName", "fields"],
                },
            },
        },
        "required": ["title", "groups"],
    },
}