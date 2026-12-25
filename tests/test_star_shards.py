import asyncio

from src.scanner import Scanner


def shards(minimum, counts):
    scanner = Scanner(token="")
    scanner._rate_limit_wait = lambda: None

    async def count(query, variables):
        return {"search": {"repositoryCount": counts.get(variables["q"], 1)}}

    scanner._graphql_query = count
    return asyncio.run(scanner._build_star_shards(minimum, 2000))


def test_inclusive_ranges_cover_every_star_count_once():
    ranges = sorted(shards(1000, {}))
    assert ranges[0][0] == 1000
    assert ranges[-1][1] is None
    for (lo, hi), (next_lo, _) in zip(ranges, ranges[1:]):
        assert lo <= hi
        assert hi + 1 == next_lo


def test_dense_two_value_range_can_still_be_split():
    ranges = shards(1198, {"stars:1198..1199": 1200})
    assert (1198, 1198) in ranges
    assert (1199, 1199) in ranges


def test_single_star_range_terminates_even_above_cap():
    ranges = shards(1199, {"stars:1199..1199": 1100})
    assert ranges.count((1199, 1199)) == 1
