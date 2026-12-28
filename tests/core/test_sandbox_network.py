"""Tests for the sandbox network config models (firewall + proxy body)."""

from blaxel.core.client.models import (
    FirewallConfig,
    ProxyConfig,
    ProxyStandby,
    ProxyTarget,
    SandboxNetwork,
)


def test_firewall_config_round_trip():
    """FirewallConfig serializes rulesets and parses them back."""
    fw = FirewallConfig(rulesets=["proxy", "dedicated-ip"])
    assert fw.to_dict() == {"rulesets": ["proxy", "dedicated-ip"]}

    parsed = FirewallConfig.from_dict({"rulesets": ["default"]})
    assert parsed.rulesets == ["default"]


def test_firewall_config_empty():
    """An empty FirewallConfig omits rulesets and from_dict of empty is None."""
    assert FirewallConfig().to_dict() == {}
    assert FirewallConfig.from_dict({}) is None


def test_proxy_config_allowed_and_forbidden_domains():
    """ProxyConfig exposes allowed/forbidden domains with camelCase keys."""
    proxy = ProxyConfig(
        allowed_domains=["api.stripe.com", "*.s3.amazonaws.com"],
        forbidden_domains=["*.malware.com"],
        bypass=["*.internal"],
    )

    serialized = proxy.to_dict()
    assert serialized["allowedDomains"] == ["api.stripe.com", "*.s3.amazonaws.com"]
    assert serialized["forbiddenDomains"] == ["*.malware.com"]
    assert serialized["bypass"] == ["*.internal"]

    parsed = ProxyConfig.from_dict(serialized)
    assert parsed.allowed_domains == ["api.stripe.com", "*.s3.amazonaws.com"]
    assert parsed.forbidden_domains == ["*.malware.com"]
    assert parsed.bypass == ["*.internal"]


def test_sandbox_network_firewall_and_subnet():
    """SandboxNetwork carries firewall + subnet and round-trips them."""
    payload = {
        "firewall": {"rulesets": ["proxy"]},
        "subnet": "sn-1",
        "proxy": {
            "allowedDomains": ["api.stripe.com"],
            "forbiddenDomains": ["*.evil.com"],
        },
    }

    network = SandboxNetwork.from_dict(payload)
    assert isinstance(network.firewall, FirewallConfig)
    assert network.firewall.rulesets == ["proxy"]
    assert network.subnet == "sn-1"
    assert isinstance(network.proxy, ProxyConfig)
    assert network.proxy.allowed_domains == ["api.stripe.com"]
    assert network.proxy.forbidden_domains == ["*.evil.com"]

    serialized = network.to_dict()
    assert serialized["firewall"] == {"rulesets": ["proxy"]}
    assert serialized["subnet"] == "sn-1"
    assert serialized["proxy"]["allowedDomains"] == ["api.stripe.com"]
    assert serialized["proxy"]["forbiddenDomains"] == ["*.evil.com"]


def test_sandbox_network_firewall_enables_proxy_ruleset():
    """The common firewall: {rulesets: ["proxy"]} shape is constructible from objects."""
    network = SandboxNetwork(firewall=FirewallConfig(rulesets=["proxy"]))
    assert network.to_dict() == {"firewall": {"rulesets": ["proxy"]}}


def test_proxy_route_standby_round_trip():
    """A routing rule carries standby with camelCase keys, typed or as a plain dict."""
    payload = {
        "routing": [
            {
                "destinations": ["api.anthropic.com"],
                "standby": {"enabled": True, "afterSeconds": 1},
            }
        ]
    }

    proxy = ProxyConfig.from_dict(payload)
    route = proxy.routing[0]
    assert isinstance(route, ProxyTarget)
    assert isinstance(route.standby, ProxyStandby)
    assert route.standby.enabled is True
    assert route.standby.after_seconds == 1
    # A missing optional list (here the rule's workspaceSecrets) reads back as [].
    assert proxy.to_dict() == {
        "routing": [{**payload["routing"][0], "workspaceSecrets": []}],
    }

    typed = ProxyTarget(
        destinations=["api.anthropic.com"],
        standby=ProxyStandby(enabled=True, after_seconds=5),
    )
    assert typed.to_dict()["standby"] == {"enabled": True, "afterSeconds": 5}

    raw = ProxyTarget(destinations=["api.anthropic.com"], standby={"enabled": False})
    assert raw.to_dict()["standby"] == {"enabled": False}


def test_proxy_route_without_standby_omits_it():
    """A routing rule without standby does not send the key."""
    assert "standby" not in ProxyTarget(destinations=["api.stripe.com"]).to_dict()

