import random
from typing import Any, Dict, List, Set


class UniqueIdGenerator:
    def __init__(self) -> None:
        self.used_ids: Set[str] = set()
        self.used_keys: Set[int] = set()

    def make_id(self, prefix: str) -> str:
        while True:
            value = f"{prefix}{random.randint(10000, 99999)}"
            if value not in self.used_ids:
                self.used_ids.add(value)
                return value

    def make_key(self) -> int:
        while True:
            value = random.randint(10000, 99999)
            if value not in self.used_keys:
                self.used_keys.add(value)
                return value


def base_form_config() -> Dict[str, Any]:
    return {
        "modelName": "formData",
        "refName": "vForm",
        "rulesName": "rules",
        "labelWidth": 150,
        "labelPosition": "left",
        "size": "",
        "labelAlign": "label-right-align",
        "cssCode": "",
        "customClass": [],
        "functions": "",
        "layoutType": "PC",
        "jsonVersion": 3,
        "onFormCreated": "",
        "onFormMounted": "",
        "onFormDataChange": "",
        "onFormValidate": "",
    }


def sanitize_semantic_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
    """
    对阶段一结果做兜底清洗：
    - 空 label 丢弃
    - checkbox 但 options 为空 -> 改为 input
    - 空 group 丢弃
    """
    title = (schema.get("title") or "").strip()
    groups = []

    for group in schema.get("groups", []):
        group_name = (group.get("groupName") or group.get("name") or "").strip() or "信息"
        fields = []

        for field in group.get("fields", []):
            label = (field.get("label") or field.get("name") or "").strip()
            if not label:
                continue

            field_type = field.get("type", "input")
            required = bool(field.get("required", False))
            options = field.get("options", [])

            if not isinstance(options, list):
                options = []

            options = [str(x).strip() for x in options if str(x).strip()]

            if field_type == "checkbox" and not options:
                field_type = "input"

            if field_type not in {"input", "textarea", "checkbox", "switch", "date", "time"}:
                field_type = "input"

            fields.append({
                "label": label,
                "type": field_type,
                "required": required,
                "options": options,
            })

        if fields:
            groups.append({
                "groupName": group_name,
                "fields": fields,
            })

    return {
        "title": title,
        "groups": groups,
    }


def make_static_text(gen: UniqueIdGenerator, title: str) -> Dict[str, Any]:
    widget_id = gen.make_id("statictext")
    return {
        "type": "static-text",
        "icon": "static-text",
        "formItemFlag": False,
        "options": {
            "name": widget_id,
            "columnWidth": "200px",
            "hidden": False,
            "textContent": title,
            "customClass": [],
            "onCreated": "",
            "onMounted": "",
            "label": "static-text",
        },
        "id": widget_id,
    }


def make_input(gen: UniqueIdGenerator, label: str, required: bool) -> Dict[str, Any]:
    widget_id = gen.make_id("input")
    return {
        "key": gen.make_key(),
        "type": "input",
        "icon": "text-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "type": "text",
            "defaultValue": "",
            "placeholder": "",
            "columnWidth": "200px",
            "size": "",
            "labelWidth": None,
            "labelHidden": False,
            "readonly": False,
            "disabled": False,
            "hidden": False,
            "clearable": True,
            "showPassword": False,
            "required": required,
            "requiredHint": "",
            "validation": "",
            "validationHint": "",
            "customClass": [],
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "minLength": None,
            "maxLength": None,
            "showWordLimit": False,
            "prefixIcon": "",
            "suffixIcon": "",
            "appendButton": False,
            "appendButtonDisabled": False,
            "buttonIcon": "custom-search",
            "onCreated": "",
            "onMounted": "",
            "onInput": "",
            "onChange": "",
            "onFocus": "",
            "onBlur": "",
            "onValidate": "",
            "onAppendButtonClick": "",
        },
        "id": widget_id,
    }


def make_textarea(gen: UniqueIdGenerator, label: str, required: bool) -> Dict[str, Any]:
    widget_id = gen.make_id("textarea")
    return {
        "type": "textarea",
        "icon": "textarea-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "rows": 3,
            "defaultValue": "",
            "placeholder": "",
            "columnWidth": "200px",
            "size": "",
            "labelWidth": None,
            "labelHidden": False,
            "readonly": False,
            "disabled": False,
            "hidden": False,
            "required": required,
            "validation": "",
            "validationHint": "",
            "customClass": [],
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "minLength": None,
            "maxLength": None,
            "showWordLimit": False,
            "onCreated": "",
            "onMounted": "",
            "onInput": "",
            "onChange": "",
            "onFocus": "",
            "onBlur": "",
            "onValidate": "",
        },
        "id": widget_id,
    }


def make_switch(gen: UniqueIdGenerator, label: str) -> Dict[str, Any]:
    widget_id = gen.make_id("switch")
    return {
        "type": "switch",
        "icon": "switch-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "defaultValue": False,
            "columnWidth": "200px",
            "labelWidth": None,
            "labelHidden": False,
            "disabled": False,
            "hidden": False,
            "customClass": "",
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "switchWidth": 40,
            "activeText": "",
            "inactiveText": "",
            "activeColor": None,
            "inactiveColor": None,
            "onCreated": "",
            "onMounted": "",
            "onChange": "",
            "onValidate": "",
        },
        "id": widget_id,
    }


def make_checkbox(gen: UniqueIdGenerator, label: str, required: bool, options: List[str]) -> Dict[str, Any]:
    widget_id = gen.make_id("checkbox")
    option_items = [
        {"label": item, "value": idx + 1}
        for idx, item in enumerate(options)
    ]
    return {
        "type": "checkbox",
        "icon": "checkbox-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "defaultValue": [],
            "columnWidth": "200px",
            "size": "",
            "displayStyle": "inline",
            "buttonStyle": False,
            "border": False,
            "labelWidth": None,
            "labelHidden": False,
            "disabled": False,
            "hidden": False,
            "optionItems": option_items,
            "required": required,
            "validation": "",
            "validationHint": "",
            "customClass": "",
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "onCreated": "",
            "onMounted": "",
            "onChange": "",
            "onValidate": "",
        },
        "id": widget_id,
    }


def make_date(gen: UniqueIdGenerator, label: str, required: bool) -> Dict[str, Any]:
    widget_id = gen.make_id("date")
    return {
        "key": gen.make_key(),
        "type": "date",
        "icon": "date-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "type": "date",
            "defaultValue": None,
            "placeholder": "",
            "columnWidth": "200px",
            "size": "",
            "autoFullWidth": True,
            "labelWidth": None,
            "labelHidden": False,
            "readonly": False,
            "disabled": False,
            "hidden": False,
            "clearable": True,
            "editable": False,
            "format": "YYYY-MM-DD",
            "valueFormat": "YYYY-MM-DD",
            "required": required,
            "requiredHint": "",
            "validation": "",
            "validationHint": "",
            "customClass": "",
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "onCreated": "",
            "onMounted": "",
            "onChange": "",
            "onFocus": "",
            "onBlur": "",
            "onValidate": "",
        },
        "id": widget_id,
    }


def make_time(gen: UniqueIdGenerator, label: str, required: bool) -> Dict[str, Any]:
    widget_id = gen.make_id("time")
    return {
        "key": gen.make_key(),
        "type": "time",
        "icon": "time-field",
        "formItemFlag": True,
        "options": {
            "name": widget_id,
            "label": label,
            "labelAlign": "",
            "defaultValue": None,
            "placeholder": "",
            "columnWidth": "200px",
            "size": "",
            "autoFullWidth": True,
            "labelWidth": None,
            "labelHidden": False,
            "readonly": False,
            "disabled": False,
            "hidden": False,
            "clearable": True,
            "editable": False,
            "format": "HH:mm:ss",
            "required": required,
            "requiredHint": "",
            "validation": "",
            "validationHint": "",
            "customClass": "",
            "labelIconClass": None,
            "labelIconPosition": "rear",
            "labelTooltip": None,
            "onCreated": "",
            "onMounted": "",
            "onChange": "",
            "onFocus": "",
            "onBlur": "",
            "onValidate": "",
        },
        "id": widget_id,
    }


def make_card(gen: UniqueIdGenerator, label: str, children: List[Dict[str, Any]]) -> Dict[str, Any]:
    widget_id = gen.make_id("card")
    return {
        "key": gen.make_key(),
        "type": "card",
        "category": "container",
        "icon": "card",
        "widgetList": children,
        "options": {
            "name": widget_id,
            "label": label,
            "hidden": False,
            "folded": False,
            "showFold": True,
            "cardWidth": "100%",
            "shadow": "never",
            "customClass": [],
        },
        "id": widget_id,
    }


def field_to_widget(gen: UniqueIdGenerator, field: Dict[str, Any]) -> Dict[str, Any]:
    field_type = field["type"]
    label = field["label"]
    required = field["required"]
    options = field.get("options", [])

    if field_type == "input":
        return make_input(gen, label, required)
    if field_type == "textarea":
        return make_textarea(gen, label, required)
    if field_type == "switch":
        return make_switch(gen, label)
    if field_type == "checkbox":
        return make_checkbox(gen, label, required, options)
    if field_type == "date":
        return make_date(gen, label, required)
    if field_type == "time":
        return make_time(gen, label, required)
    return make_input(gen, label, required)


def render_vform_from_semantic(semantic_schema: Dict[str, Any]) -> Dict[str, Any]:
    gen = UniqueIdGenerator()
    semantic_schema = sanitize_semantic_schema(semantic_schema)
    widget_list: List[Dict[str, Any]] = []

    title = semantic_schema.get("title", "").strip()
    if title:
        widget_list.append(make_static_text(gen, title))

    for group in semantic_schema.get("groups", []):
        group_name = group.get("groupName", "信息").strip() or "信息"
        fields = group.get("fields", [])

        children = [field_to_widget(gen, field) for field in fields]
        if children:
            widget_list.append(make_card(gen, group_name, children))

    return {
        "widgetList": widget_list,
        "formConfig": base_form_config(),
    }