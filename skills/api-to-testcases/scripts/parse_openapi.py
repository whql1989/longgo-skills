#!/usr/bin/env python3
"""Parse a Swagger 2.0 / OpenAPI 3.x JSON or YAML spec into a structured interface inventory.

Usage:
    python parse_openapi.py <spec-file> [-o output.json]

Prints the inventory JSON to stdout when -o is omitted.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def load_spec(path):
    raw = Path(path).read_text(encoding="utf-8")
    stripped = raw.lstrip()
    if stripped.startswith("{"):
        return json.loads(raw)
    if yaml is None:
        raise RuntimeError(
            "PyYAML is required to parse YAML specs. Install it with: pip install pyyaml"
        )
    return yaml.safe_load(raw)


def resolve_ref(spec, ref):
    """Resolve a local '#/...' reference. Returns {} on failure."""
    if not ref or not ref.startswith("#/"):
        return {}
    node = spec
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict):
            return {}
        node = node.get(part)
        if node is None:
            return {}
    return node


def deref(spec, obj, depth=0):
    """Recursively resolve local $ref inside an object, with cycle guard."""
    if depth > 10:
        return {}
    if isinstance(obj, dict):
        if "$ref" in obj:
            target = resolve_ref(spec, obj["$ref"])
            return deref(spec, target, depth + 1)
        return {k: deref(spec, v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, list):
        return [deref(spec, item, depth + 1) for item in obj]
    return obj


def is_swagger2(spec):
    return str(spec.get("swagger", "")).startswith("2")


def schema_fields(spec, schema):
    """Extract field metadata from a resolved schema object."""
    if not schema:
        return []
    fields = []
    props = schema.get("properties", {}) or {}
    required = set(schema.get("required", []) or [])
    for name, prop in props.items():
        prop = prop or {}
        fields.append({
            "name": name,
            "type": prop.get("type"),
            "format": prop.get("format"),
            "required": name in required,
            "enum": prop.get("enum"),
            "minimum": prop.get("minimum"),
            "maximum": prop.get("maximum"),
            "minLength": prop.get("minLength"),
            "maxLength": prop.get("maxLength"),
            "example": prop.get("example"),
            "description": prop.get("description"),
            "itemsType": (prop.get("items") or {}).get("type"),
        })
    return fields


def parse_parameters(spec, op, path_item, swagger2):
    """Merge operation-level and path-level parameters, resolve bodies."""
    raw_params = (path_item.get("parameters") or []) + (op.get("parameters") or [])
    params = []
    body_fields = []
    body_content_type = None

    for param in raw_params:
        param = deref(spec, param)
        if swagger2 and param.get("in") == "body":
            body_fields = schema_fields(spec, param.get("schema"))
            body_content_type = "application/json"
            continue
        if param.get("in") == "formData":
            body_fields.append({
                "name": param.get("name"),
                "type": param.get("type"),
                "format": param.get("format"),
                "required": bool(param.get("required")),
                "enum": param.get("enum"),
                "description": param.get("description"),
            })
            body_content_type = "multipart/form-data"
            continue
        params.append({
            "name": param.get("name"),
            "in": param.get("in"),
            "type": param.get("type"),
            "format": param.get("format"),
            "required": bool(param.get("required")),
            "enum": param.get("enum"),
            "minimum": param.get("minimum"),
            "maximum": param.get("maximum"),
            "minLength": param.get("minLength"),
            "maxLength": param.get("maxLength"),
            "example": param.get("example"),
            "description": param.get("description"),
        })

    if not swagger2:
        body = op.get("requestBody")
        if body:
            body = deref(spec, body)
            content = body.get("content", {}) or {}
            for ctype, media in content.items():
                body_content_type = ctype
                body_fields = schema_fields(spec, (media or {}).get("schema"))
                break

    return params, body_fields, body_content_type


def parse_responses(spec, op):
    responses = []
    for code, resp in (op.get("responses") or {}).items():
        resp = deref(spec, resp)
        fields = []
        content = resp.get("content", {}) or {}
        if content:
            media = next(iter(content.values()), {}) or {}
            fields = schema_fields(spec, media.get("schema"))
        elif resp.get("schema"):
            fields = schema_fields(spec, resp.get("schema"))
        responses.append({
            "code": str(code),
            "description": resp.get("description"),
            "fields": fields,
        })
    return responses


def parse_security(spec, op, swagger2):
    if swagger2:
        return op.get("security") or spec.get("security") or []
    schemes = ((spec.get("components") or {}).get("securitySchemes") or {})
    used = op.get("security")
    if used is None:
        used = spec.get("security") or []
    result = []
    for item in used:
        if not item:
            continue
        for name in item:
            scheme = schemes.get(name, {}) or {}
            result.append({
                "name": name,
                "type": scheme.get("type"),
                "scheme": scheme.get("scheme"),
            })
    return result


def build_inventory(spec):
    swagger2 = is_swagger2(spec)
    endpoints = []
    for path, path_item in (spec.get("paths") or {}).items():
        if not isinstance(path_item, dict):
            continue
        for method, op in path_item.items():
            if method.lower() not in HTTP_METHODS or not isinstance(op, dict):
                continue
            params, body_fields, body_ct = parse_parameters(spec, op, path_item, swagger2)
            endpoints.append({
                "path": path,
                "method": method.upper(),
                "operationId": op.get("operationId") or f"{method.lower()}{path.replace('/', '_').replace('{', '').replace('}', '')}",
                "summary": op.get("summary") or op.get("description") or "",
                "tags": op.get("tags") or [],
                "parameters": params,
                "requestBody": {
                    "contentType": body_ct,
                    "fields": body_fields,
                } if body_fields or body_ct else None,
                "responses": parse_responses(spec, op),
                "security": parse_security(spec, op, swagger2),
            })
    return {
        "specVersion": spec.get("openapi") or spec.get("swagger"),
        "title": ((spec.get("info") or {}).get("title")),
        "basePath": spec.get("basePath") or "",
        "servers": [s.get("url") for s in (spec.get("servers") or []) if s.get("url")],
        "endpointCount": len(endpoints),
        "endpoints": endpoints,
    }


def main():
    parser = argparse.ArgumentParser(description="Parse Swagger/OpenAPI into an interface inventory")
    parser.add_argument("spec", help="Path to the Swagger/OpenAPI JSON or YAML file")
    parser.add_argument("-o", "--output", help="Output JSON path (default: stdout)")
    args = parser.parse_args()

    try:
        spec = load_spec(args.spec)
        inventory = build_inventory(spec)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    text = json.dumps(inventory, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"Wrote {inventory['endpointCount']} endpoints to {args.output}")
    else:
        print(text)


if __name__ == "__main__":
    main()
