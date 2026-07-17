"""Tool-declaration translation: neutral ToolDecl -> SDK-native shapes.

Three outputs:
- Gemini: types.FunctionDeclaration with types.Schema tree
- OpenAI: {"type": "function", "function": {"name", "description", "parameters": <JSON-Schema>}}
- Anthropic: {"name", "description", "input_schema": <JSON-Schema>}

Nullable-string handling is the one tricky case: Gemini uses
Schema(nullable=True); OpenAI and Anthropic use {"type": ["string", "null"]}
and omit the field from `required`.
"""

from __future__ import annotations

from typing import Any

from google.genai import types as gtypes

from .base import ToolDecl, ToolParam


_GEMINI_TYPE_MAP: dict[str, gtypes.Type] = {
    "string": gtypes.Type.STRING,
    "integer": gtypes.Type.INTEGER,
    "number": gtypes.Type.NUMBER,
    "boolean": gtypes.Type.BOOLEAN,
    "object": gtypes.Type.OBJECT,
    "array": gtypes.Type.ARRAY,
}


def _param_to_gemini_schema(param: ToolParam) -> gtypes.Schema:
    schema = gtypes.Schema(
        type=_GEMINI_TYPE_MAP[param.type],
        description=param.description,
        nullable=param.nullable or None,
        enum=param.enum,
    )
    if param.type == "array" and param.items is not None:
        schema.items = _param_to_gemini_schema(param.items)
    return schema


def to_gemini(decl: ToolDecl) -> gtypes.FunctionDeclaration:
    properties: dict[str, gtypes.Schema] = {}
    for param in decl.params:
        properties[param.name] = _param_to_gemini_schema(param)
    parameters = gtypes.Schema(
        type=gtypes.Type.OBJECT,
        properties=properties,
        required=list(decl.required) or None,
    )
    return gtypes.FunctionDeclaration(
        name=decl.name,
        description=decl.description,
        parameters=parameters,
    )


def _param_to_json_schema(param: ToolParam) -> dict[str, Any]:
    if param.nullable:
        node: dict[str, Any] = {"type": [param.type, "null"]}
    else:
        node = {"type": param.type}
    if param.description:
        node["description"] = param.description
    if param.enum:
        node["enum"] = list(param.enum)
    if param.type == "array" and param.items is not None:
        node["items"] = _param_to_json_schema(param.items)
    return node


def to_openai(decl: ToolDecl) -> dict[str, Any]:
    properties: dict[str, Any] = {}
    for param in decl.params:
        properties[param.name] = _param_to_json_schema(param)
    parameters: dict[str, Any] = {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
    }
    if decl.required:
        parameters["required"] = list(decl.required)
    return {
        "type": "function",
        "function": {
            "name": decl.name,
            "description": decl.description,
            "parameters": parameters,
        },
    }


def to_anthropic(decl: ToolDecl) -> dict[str, Any]:
    properties: dict[str, Any] = {}
    for param in decl.params:
        properties[param.name] = _param_to_json_schema(param)
    input_schema: dict[str, Any] = {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
    }
    if decl.required:
        input_schema["required"] = list(decl.required)
    return {
        "name": decl.name,
        "description": decl.description,
        "input_schema": input_schema,
    }
