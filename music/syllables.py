"""Find the syllables in a spoken line, and give each one a note."""
import itertools
import re

import numpy as np

FRAME = 0.005  # seconds, the same as the vocoder's frames
ODD = {"every": 2, "favourite": 2, "recipe": 3, "people": 2, "being": 2, "idea": 3, "area": 3,
       "something": 2, "sometimes": 2, "someone": 2, "maybe": 2, "piano": 3}


def count_word(word):
    word = re.sub(r"[^a-z]", "", word.lower().replace("’", "'").split("'")[0])
    if word in ODD:
        return ODD[word]
    groups = len(re.findall(r"[aeiouy]+", word))
    if re.search(r"[^aeiouyl]e$|[aeiouy]le$", word) or re.search(r"[^aeiouytd]ed$", word) \
            or re.search(r"[^aeiouyscxzgh]es$", word):
        groups -= 1  # the silent e in "wrote", "asked" and "times"
    return max(1, groups)


def words(text):
    return re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", text)


def count(text):
    return sum(count_word(w) for w in words(text))


def swing(text, onsets, end):
    """Sing "AN-swer", not "an-SWER": the weak half of a two-part word comes late and short."""
    moved, n = list(onsets), 0
    for word in words(text):
        size = count_word(word)
        if size == 2 and not re.match(r"(a(bout|gain|go|lone|way|round)|be|un|to|outside|re(ply|ceive|member))", word.lower()):
            after = moved[n + 2] if n + 2 < len(moved) else end
            moved[n + 1] += 0.35 * min(after - onsets[n + 1], onsets[n + 1] - onsets[n])
        n += size
    return moved


def pauses(text):
    """Which syllables come straight after a comma or a full stop."""
    counts = [count(phrase) for phrase in re.split(r"[,.;:!?]", text)]
    return {int(n) for n in np.cumsum(counts)[:-1] if 0 < n < sum(counts)}


def find(pitch, tone, wanted, after_pause=()):
    """(vowel start, vowel end) in frames for each syllable, or None if they can't be found.

    A syllable is a hump of loudness in the range where vowels live. We take the set of
    humps that is tallest and most evenly spread, with a longer gap at each comma.
    """
    hz = np.linspace(0, 12000, tone.shape[1])
    power = tone[:, (hz > 300) & (hz < 3000)].sum(axis=1) * (pitch > 0)
    level = 10 * np.log10(power / max(power.max(), 1e-12) + 1e-5)
    window = np.hanning(11)
    level = np.convolve(np.pad(level, 5, mode="edge"), window / window.sum(), "valid")
    counts = np.diff([0, *sorted(after_pause), wanted])
    cuts = silences(level, counts)
    if cuts:  # we can hear the commas, so each phrase keeps its own syllables
        edges, found = [0, *cuts, len(level)], []
        for start, end, size in zip(edges, edges[1:], counts):
            phrase = phrase_in(level[start:end], int(size))
            if not phrase:
                break
            found += [(a + start, b + start) for a, b in phrase]
        else:
            return found
    return humps_in(level, wanted, after_pause)


def silences(level, counts):
    """The middle of the quiet gap at each comma: the long gaps that leave every phrase at one pace."""
    loud = np.flatnonzero(level > -30)
    gaps = [(int(a), int(b)) for a, b in zip(loud, loud[1:]) if b - a > 14]  # 70 ms
    best = None
    for chosen in itertools.combinations(gaps, len(counts) - 1):
        starts, ends = [int(loud[0])] + [b for _, b in chosen], [a for a, _ in chosen] + [int(loud[-1])]
        pace = np.log([(end - start + 1) / size for start, end, size in zip(starts, ends, counts)])
        cost = np.ptp(pace) - 0.5 * sum(np.log(b - a) for a, b in chosen)
        if best is None or cost < best[0]:
            best = cost, [(a + b) // 2 for a, b in chosen], np.ptp(pace)
    return best[1] if best and best[1] and best[2] < 0.9 else None


def phrase_in(level, wanted):
    """One phrase. If two syllables share a hump ("-swer us"), cut one in half."""
    found = humps_in(level, wanted)
    if not found and wanted > 2:
        found = humps_in(level, wanted - 1)
        if found:
            n = len(found) - 1  # words run together most at the end of a phrase
            if found[n][1] - found[n][0] < 10:  # 50 ms
                n = max(range(len(found)), key=lambda i: found[i][1] - found[i][0])
            start, end = found[n]
            middle = (start + end) // 2
            if end - start < 8:
                return None
            found[n: n + 1] = [(start, middle - 1), (middle + 1, end)]
    return found


def humps_in(level, wanted, after_pause=()):
    """The best `wanted` humps in one stretch of loudness."""
    peaks = [i for i in range(1, len(level) - 1)
             if level[i] >= level[i - 1] and level[i] > level[i + 1] and level[i] > -20]
    if len(peaks) < min(wanted, max(2, wanted // 2)):
        return None
    # A vowel running into another ("we are") has no dip, so offer places inside long humps too.
    places = sorted(set(peaks) | {i for i in range(0, len(level), 8) if level[i] > -15 and i <= peaks[-1]})
    if len(places) < wanted:
        return None
    usual = (peaks[-1] - peaks[0]) / max(1, wanted - 1 + len(after_pause))
    if not usual:  # a single peak
        if wanted > 1:
            return None
        usual = 1
    humps = np.array(peaks)

    def worth(i):
        return level[i] / 10 + (1.5 if np.abs(humps - i).min() == 0 else 0)

    def step(a, b, due):
        gap = b - a
        if gap < 20:  # 100 ms is too quick for two syllables
            return -np.inf
        dip = min(level[a], level[b]) - level[a:b].min()
        return min(dip, 12) / 4 - 3 * np.log(gap / due) ** 2

    best = [[worth(p) - (p - peaks[0]) / usual if p >= peaks[0] - 1 else -np.inf for p in places]]
    came = []
    for n in range(1, wanted):
        due = usual * (2 if n in after_pause else 1)
        row, back = [], []
        for b, place in enumerate(places):
            options = [best[-1][a] + step(places[a], place, due) for a in range(b)]
            top = int(np.argmax(options)) if options else 0
            row.append(options[top] + worth(place) if options else -np.inf)
            back.append(top)
        best.append(row)
        came.append(back)
    ends = [score - (peaks[-1] - p) / usual for score, p in zip(best[-1], places)]
    if not np.isfinite(max(ends)):
        return None
    at = int(np.argmax(ends))
    chosen = [at]
    for back in reversed(came):
        chosen.append(back[chosen[-1]])
    middles = [places[i] for i in reversed(chosen)]

    lows = [0] + [a + int(np.argmin(level[a:b])) for a, b in zip(middles, middles[1:])] + [len(level) - 1]
    found = []
    for n, middle in enumerate(middles):
        before, after = lows[n], lows[n + 1]
        start, end = middle, middle
        while start > before and level[start - 1] > level[middle] - 6:
            start -= 1
        while end < after and level[end + 1] > level[middle] - 6:
            end += 1
        found.append((start, max(end, start + 1)))
    return found


def starts(notes, beats, syllables):
    """The beat each syllable starts on. Few syllables hold notes. Many share them."""
    slots = [[float(at), float(size), note] for at, size, note in
             zip(np.cumsum([0] + list(beats[:-1])), beats, notes)]
    if len(slots) > syllables and len(slots) > 1 and slots[-1][2] == slots[-2][2]:
        slots[-2][1] += slots.pop()[1]  # the last word is the one to hold
    while len(slots) > syllables:
        def cost(i):
            return (slots[i][2] != slots[i + 1][2], slots[i][1] + slots[i + 1][1], -i)
        i = min(range(len(slots) - 1), key=cost)
        slots[i][1] += slots.pop(i + 1)[1]
    while len(slots) < syllables:
        i = max(range(len(slots)), key=lambda i: (slots[i][1], -i))
        at, size, note = slots[i]
        slots[i: i + 1] = [[at, size / 2, note], [at + size / 2, size / 2, note]]
    return [s[0] for s in slots]


def word_times(text, notes, beats, seconds, lead, tail):
    """When each word starts, in seconds, so the caption can follow the singing."""
    total = sum(beats)
    beat = (seconds - lead - tail) / total
    onsets = swing(text, starts(notes, beats, count(text)), total)
    firsts = np.cumsum([0] + [count_word(w) for w in words(text)])[:-1]
    return [round(float(lead + onsets[n] * beat), 2) for n in firsts]


def warp(found, onsets, end, frames, length):
    """For each output frame, the spoken frame to use. Vowels stretch a lot, consonants a little."""
    slower = np.clip(((end - onsets[0]) / length) ** 0.5, 1, 1.8)
    out, spoken = [], []

    def pin(at, frame):
        if not out or (at > out[-1] and frame > spoken[-1]):
            out.append(at)
            spoken.append(frame)

    lead = min(found[0][0], onsets[0])
    pin(max(0, onsets[0] - lead), found[0][0] - lead)
    for n, (start, stop) in enumerate(found):
        pin(onsets[n], start)
        if n + 1 < len(found):
            room = onsets[n + 1] - onsets[n]
            between = min(slower * (found[n + 1][0] - stop), 0.5 * room)
            pin(onsets[n + 1] - between, stop)
        else:
            pin(end, stop)
            pin(min(frames - 1, end + length - 1 - stop), length - 1)
    return np.interp(np.arange(frames), out, spoken)
