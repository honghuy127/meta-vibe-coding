"""What the coding agent must return, and the closed JSON schema sent to it."""

from typing import Literal

from pydantic import Field

from .models import Model, Text

# Claude Code's --json-schema enforces these; the Codex subset leaves them to local validation.
BOUND_KEYWORDS = ('minItems', 'minLength')


class Question(Model):
    text: Text
    decision: Text


class Confirmed(Model):
    """Something the owner said, with their exact words."""
    statement: Text
    quote: Text


class Risk(Model):
    level: Literal["low", "medium", "high", "unknown"]
    reasons: list[Text] = Field(min_length=1)


class Recommendation(Model):
    summary: Text
    rationale: list[Text]
    alternatives: list[Text]


class DeveloperView(Model):
    disposition: Literal["needs_answer", "provisional", "ready"]
    goal: Text
    confirmed: list[Confirmed]
    users: list[Text]
    requirements: list[Text]
    constraints: list[Text]
    data_access: list[Text]
    risk: Risk
    recommendation: Recommendation
    assumptions: list[Text]
    open_questions: list[Text]
    acceptance_criteria: list[Text]
    owner_responsibilities: list[Text]


class ChatReply(Model):
    question: Question | None
    owner_view: Text
    developer_view: DeveloperView


def native_schema(model: type[Model], *, bounds: bool = False) -> dict:
    """Use a conservative schema subset; retain all semantic/bound checks locally.
    With bounds, also keep minimum lengths so constrained decoding cannot return empty
    required text or lists (an empty skeleton was observed on 2026-11-15)."""
    def compile_node(node):
        if any(key in node for key in ('oneOf', 'allOf', 'not', 'if', 'then', 'else', 'prefixItems', 'patternProperties')):
            raise ValueError('Unsupported structural native schema keyword')
        result = {}
        for key in ('$ref', 'type', 'enum', 'description') + (BOUND_KEYWORDS if bounds else ()):
            if key in node:
                result[key] = node[key]
        if 'const' in node:
            result['enum'] = [node['const']]
        if '$defs' in node:
            result['$defs'] = {key: compile_node(value) for key, value in node['$defs'].items()}
        if 'anyOf' in node:
            result['anyOf'] = [compile_node(value) for value in node['anyOf']]
        if 'items' in node:
            result['items'] = compile_node(node['items'])
        if node.get('type') == 'object':
            if node.get('additionalProperties') is not False:
                raise ValueError('Native responses require closed objects, not arbitrary maps')
            result['properties'] = {key: compile_node(value) for key, value in node.get('properties', {}).items()}
            result['required'] = list(result['properties'])
            result['additionalProperties'] = False
        return result
    return compile_node(model.model_json_schema())
