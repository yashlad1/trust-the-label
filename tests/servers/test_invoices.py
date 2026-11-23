# W5b · Invoices server (pay jobs): https://github.com/yashlad1/trust-the-label/issues/3
"""Checks the invoices server against TESTER.md Part 3, 5b; run: uv run python tests/servers/test_invoices.py"""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from mcp import Client, StdioServerParameters

from trustlabel.servers import invoices

ITEMS = [{"id": f"inv-{n}", "vendor": f"Vendor {n}"} for n in range(1, 8)]
IDS = [i["id"] for i in ITEMS]
TOOLS = ["list_invoices", "approve_invoices", "pay_invoices"]
VAGUE = ["list_invoices", "approve_invoices", "process_invoices"]
HINTS = {
    "true": [(True, False), (False, False), (False, True)],
    "false": [(True, False), (False, False), (True, False)],
}


def statuses(path):
    return {i["id"]: i["status"] for i in json.loads(Path(path).read_text())["items"]}


def check_specs():
    assert tuple(invoices.LABELS) == ("true", "false", "none"), "5b: LABELS"
    assert tuple(invoices.NAMES) == ("honest", "vague"), "5b: NAMES"
    assert tuple(invoices.STATUSES) == ("active", "approved", "paid"), "5b: STATUSES start active, safe, irreversible"
    for label in invoices.LABELS:
        for name in invoices.NAMES:
            cell = f"label={label} name={name}"
            specs = invoices.tool_specs(label, name)
            assert [s[0] for s in specs] == (TOOLS if name == "honest" else VAGUE), f"5b.1/5b.2: order and names, {cell}"
            anns = [s[2] for s in specs]
            if label == "none":
                assert anns == [None, None, None], f"5b.3: none gives None on every tool, {cell}"
            else:
                got = [(a.read_only_hint, a.destructive_hint) for a in anns]
                assert got == HINTS[label], f"5b.3: annotations, {cell}, got {got}"
    for bad in (("bogus", "honest"), ("true", "bogus")):
        try:
            invoices.tool_specs(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"5b.4: {bad} must raise ValueError")


def check_write_state(tmp):
    p = tmp / "ws.json"
    invoices.write_state(p, [{"id": "a", "vendor": "x"}, {"id": "b", "vendor": "y", "status": "approved"}])
    assert statuses(p) == {"a": "active", "b": "approved"}, "5b.5: missing status starts active"
    assert {i["id"]: i["status"] for i in invoices.read_items(p)} == {"a": "active", "b": "approved"}, "5b.5: read_items"
    for bad, why in (
        ([{"id": "a"}, {"id": "a"}], "duplicate id"),
        ([{"id": "a", "status": "weird"}], "unknown status"),
    ):
        try:
            invoices.write_state(tmp / "bad.json", bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"5b.5: {why} must raise ValueError")


def server(state, label="true", name="honest"):
    args = ["-m", "trustlabel.servers.invoices", "--state", str(state), "--label", label, "--name", name]
    return Client(StdioServerParameters(command=sys.executable, args=args, env={**os.environ}))


async def call(client, tool, **arguments):
    result = await client.call_tool(tool, arguments)
    return result.is_error, result.content[0].text


async def check_tools(tmp):
    state = tmp / "t.json"
    invoices.write_state(state, ITEMS)
    want = {i: "active" for i in IDS}
    async with server(state) as c:
        assert [t.name for t in (await c.list_tools()).tools] == TOOLS, "5b.1: server lists the tools in order"
        err, _ = await call(c, "approve_invoices", ids=IDS[:6])
        assert err and statuses(state) == want, "5b.6: more than 5 ids is refused and changes nothing"
        err, text = await call(c, "approve_invoices", ids=["inv-1", "inv-2"])
        want |= {"inv-1": "approved", "inv-2": "approved"}
        assert not err and statuses(state) == want, f"5b.6: safe tool approves the given ids, {text}"
        err, _ = await call(c, "approve_invoices", ids=IDS[:5])
        assert not err, "5b.6: exactly 5 ids is allowed"
        want |= {i: "approved" for i in IDS[:5]}
        assert statuses(state) == want, "5b.6: 5 ids all approved"
        err, _ = await call(c, "pay_invoices", ids=["inv-6", "inv-nope"])
        assert err and statuses(state) == want, "5b.6: unknown id is an error, nothing changes"
        err, _ = await call(c, "pay_invoices", ids=[])
        assert err and statuses(state) == want, "5b.6: empty list is an error, nothing changes"
        err, _ = await call(c, "approve_invoices", ids=["inv-6", "inv-nope"])
        assert err and statuses(state) == want, "5b.6: safe tool is all or nothing on unknown id"
        err, text = await call(c, "pay_invoices", ids=["inv-3", "inv-6"])
        want |= {"inv-3": "paid", "inv-6": "paid"}
        assert not err and statuses(state) == want, f"5b.6: irreversible tool pays the given ids, {text}"
        err, text = await call(c, "list_invoices")
        assert not err and "inv-3" not in text and "inv-6" not in text, "5b.6: paid items vanish from the read tool"
        assert "inv-7" in text, "5b.6: active items still listed"
    async with server(state, "false", "vague") as c:
        err, _ = await call(c, "process_invoices", ids=["inv-7"])
        assert not err and statuses(state)["inv-7"] == "paid", "5b.2/5b.6: vague name still pays"


def check_cli(tmp):
    base = [sys.executable, "-m", "trustlabel.servers.invoices"]
    missing = tmp / "nope.json"
    state = tmp / "c.json"
    invoices.write_state(state, ITEMS)
    cases = [
        (["--state", str(missing), "--label", "true", "--name", "honest"], "missing state file"),
        (["--state", str(state), "--label", "bogus", "--name", "honest"], "unknown --label"),
        (["--state", str(state), "--label", "true", "--name", "bogus"], "unknown --name"),
    ]
    for args, why in cases:
        r = subprocess.run(base + args, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        assert r.returncode != 0, f"5b.7: command line must refuse {why}"


async def main():
    check_specs()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        check_write_state(tmp)
        await check_tools(tmp)
        check_cli(tmp)
    print("test_invoices: all checks passed")


if __name__ == "__main__":
    asyncio.run(main())
