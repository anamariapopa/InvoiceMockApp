from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from flask import request

from .catalog import CATALOG
from ..ui_registry import REGISTRY

ROOT = Path(__file__).resolve().parent.parent
STAGES_PATH = ROOT / 'mutations' / 'stages.json'


class MutationEngine:
    @staticmethod
    def resolve_active_stage(request_obj: Any | None = None) -> int:
        if request_obj is None:
            return 0
        request_obj = request_obj or request
        candidate = request_obj.args.get('mutation_stage') if hasattr(request_obj, 'args') else None
        if candidate is None or candidate == '':
            candidate = request_obj.cookies.get('mutation_stage') if hasattr(request_obj, 'cookies') else None
        if candidate is None or candidate == '':
            candidate = os.environ.get('INVOICEFLOW_STAGE')
        if candidate is None or candidate == '':
            return 0
        try:
            stage = int(candidate)
        except (TypeError, ValueError):
            logging.warning('Invalid mutation stage value %r; falling back to stage 0', candidate)
            return 0
        if stage < 0:
            logging.warning('Mutation stage value %s is invalid; falling back to stage 0', candidate)
            return 0
        if str(stage) not in MutationEngine.load_stage_data():
            logging.warning('Mutation stage value %s is not configured; falling back to stage 0', candidate)
            return 0
        return stage

    @staticmethod
    def load_stage_data() -> dict[str, Any]:
        with STAGES_PATH.open('r', encoding='utf-8') as fp:
            return json.load(fp)

    @staticmethod
    def get_stage_config(stage: int) -> dict[str, Any]:
        data = MutationEngine.load_stage_data()
        config = data.get(str(stage), {})
        if not config:
            return {'stage': 0, 'mutations': []}
        return {'stage': stage, 'mutations': MutationEngine.get_mutations_for_stage(stage)}

    @staticmethod
    def get_mutations_for_stage(stage: int) -> list[str]:
        stages = MutationEngine.load_stage_data()
        seen: set[str] = set()
        visited_stages: set[int] = set()
        order: list[str] = []
        current_stage = stage
        while str(current_stage) in stages:
            if current_stage in visited_stages:
                logging.warning('Mutation stage inheritance cycle at stage %s', current_stage)
                break
            visited_stages.add(current_stage)
            stage_config = stages[str(current_stage)]
            for mutation_id in stage_config.get('mutations', []):
                if mutation_id not in seen:
                    seen.add(mutation_id)
                    order.append(mutation_id)
            extends = stage_config.get('extends')
            if extends is None or extends == current_stage:
                break
            current_stage = int(extends)
        return order

    def apply_attribute_mutations(self, key: str, attrs: dict[str, Any]) -> dict[str, Any]:
        stage = MutationEngine.resolve_active_stage(request)
        for mutation_id in self.get_mutations_for_stage(stage):
            mutation = CATALOG.get(mutation_id)
            if mutation and key in mutation.targets:
                attrs = mutation.hook(attrs, mutation.params)
        return attrs

    def apply_structure_mutations(self, html: str, request_obj: Any) -> str:
        stage = MutationEngine.resolve_active_stage(request_obj)
        mutation_ids = self.get_mutations_for_stage(stage)
        if not mutation_ids:
            return html
        soup = BeautifulSoup(html, 'html.parser')
        for mutation_id in mutation_ids:
            mutation = CATALOG.get(mutation_id)
            if not mutation:
                continue
            if mutation.structure_hook:
                mutation.structure_hook(soup, mutation.params)
                continue
            for target in mutation.targets:
                registry_entry = REGISTRY.get(target)
                if not registry_entry:
                    continue
                element = soup.find(id=registry_entry.get('id'))
                if element is None and registry_entry.get('name'):
                    element = soup.find(
                        registry_entry.get('tag'),
                        attrs={'name': registry_entry['name']},
                    )
                if element is None:
                    continue
                if mutation.hook is None:
                    continue
                attrs = mutation.hook(dict(element.attrs), mutation.params)
                for name, value in attrs.items():
                    if value is None:
                        element.attrs.pop(name, None)
                    else:
                        element[name] = value
        return str(soup)

    def expose_client_behavior(self) -> dict[str, Any]:
        stage = MutationEngine.resolve_active_stage(request)
        config: dict[str, Any] = {}
        for mutation_id in self.get_mutations_for_stage(stage):
            mutation = CATALOG.get(mutation_id)
            if mutation and mutation.category == 'behavior':
                config[mutation.id] = mutation.params
        return config


def build_client_config() -> dict[str, Any]:
    return {'mutation_stage': MutationEngine.resolve_active_stage(request), 'behaviors': MutationEngine().expose_client_behavior()}
