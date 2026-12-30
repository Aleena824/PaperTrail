from papertrail.solver import choose, expand, match, order


def section(heading, words, *concepts):
    return {"heading": heading, "words": words, "concepts": set(concepts)}


def test_match_understands_shorthand():
    assert match("How does RAG work?", {"retrieval", "bleu"}) == {"retrieval"}


def test_expand_follows_chain_and_skips_known():
    requires = {"c": {"b"}, "b": {"a"}}
    assert expand({"c"}, requires, set()) == {"a", "b", "c"}
    assert expand({"c"}, requires, {"b"}) == {"c"}


def test_choose_prefers_more_concepts_per_minute():
    long = section("long", 1500, "a", "b")
    short = section("short", 300, "a", "b")
    assert choose([long, short], {"a", "b"}, 60) == [short]


def test_choose_respects_time_limit():
    assert choose([section("big", 3000, "a")], {"a"}, 5) == []


def test_order_puts_prerequisite_first():
    basics, advanced = section("basics", 100, "a"), section("advanced", 100, "b")
    assert order([advanced, basics], {"b": {"a"}}) == [basics, advanced]


def test_order_survives_a_cycle():
    one, two = section("one", 100, "a"), section("two", 100, "b")
    assert len(order([one, two], {"a": {"b"}, "b": {"a"}})) == 2