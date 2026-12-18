"""Tests for VolumeTemplateInstance: the body it sends and how it reads errors."""

import pytest

from blaxel.core.client.models import VolumeTemplate, VolumeTemplateSource
from blaxel.core.volume import template as template_module
from blaxel.core.volume.template import VolumeTemplateInstance, _template

SOURCE = {
    "image": "blaxel/base-image:latest",
    "command": ["sh", "-c", "true"],
    "size": 10240,
    "files": [
        {
            "name": "deps.tar.zst",
            "url": "https://example.com/deps.tar.zst",
            "size": 7,
            "extract": "tar.zst",
        }
    ],
}


def test_dict_config_becomes_a_template_with_its_source():
    body = _template({"name": "node-modules", "source": SOURCE, "description": "deps"}).to_dict()
    assert body["metadata"]["name"] == "node-modules"
    assert body["metadata"]["displayName"] == "node-modules"
    assert body["spec"]["description"] == "deps"
    assert body["spec"]["source"] == SOURCE


def test_config_without_source_is_refused():
    with pytest.raises(ValueError, match="source is required"):
        _template({"name": "node-modules"})


@pytest.mark.asyncio
async def test_update_keeps_the_template_and_replaces_its_source(monkeypatch):
    current = _template({"name": "node-modules", "source": SOURCE, "description": "deps"})
    sent = {}

    async def fake_get(volume_template_name, client):
        return current

    async def fake_update(volume_template_name, client, body):
        sent["name"] = volume_template_name
        sent["body"] = body.to_dict()
        return body

    monkeypatch.setattr(template_module, "get_volume_template", fake_get)
    monkeypatch.setattr(template_module, "update_volume_template", fake_update)

    new_source = dict(SOURCE, size=20480)
    updated = await VolumeTemplateInstance.update("node-modules", new_source)

    assert sent["name"] == "node-modules"
    assert sent["body"]["spec"]["description"] == "deps"
    assert sent["body"]["spec"]["source"]["size"] == 20480
    assert isinstance(updated.source, VolumeTemplateSource)
    assert isinstance(updated.template, VolumeTemplate)
