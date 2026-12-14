"""Мінімальний SNBT-парсер/писар у стилі FTB Quests (табуляції, ключі без лапок)."""
import json, re


class Raw(str):
    """Число/булеве як є (1L, 0.0d, true)."""


def parse(text):
    i = 0
    n = len(text)

    def ws():
        nonlocal i
        while i < n and text[i] in ' \t\r\n,':
            i += 1

    def value():
        nonlocal i
        ws()
        c = text[i]
        if c == '{':
            i += 1; d = {}
            while True:
                ws()
                if text[i] == '}': i += 1; return d
                m = re.compile(r'"((?:[^"\\]|\\.)*)"|([A-Za-z0-9_.+\-]+)').match(text, i)
                key = json.loads('"' + m.group(1) + '"') if m.group(1) is not None else m.group(2)
                i = m.end(); ws()
                assert text[i] == ':', (text[i - 30:i + 30])
                i += 1
                d[key] = value()
        if c == '[':
            i += 1; arr = []
            ws()
            if text.startswith(('I;', 'L;', 'B;'), i): raise ValueError('typed array')
            while True:
                ws()
                if text[i] == ']': i += 1; return arr
                arr.append(value())
        if c == '"':
            m = re.compile(r'"((?:[^"\\]|\\.)*)"').match(text, i)
            i = m.end()
            return json.loads('"' + m.group(1) + '"')
        m = re.compile(r'[^\s,\]\}]+').match(text, i)
        i = m.end()
        return Raw(m.group(0))

    v = value()
    return v


def q(s):
    return json.dumps(s, ensure_ascii=False)


def dump(v, ind=0):
    t = '\t'
    if isinstance(v, dict):
        if not v: return '{ }'
        lines = ['{']
        for k in sorted(v):
            key = k if re.fullmatch(r'[A-Za-z0-9_.+\-]+', k) else q(k)
            lines.append(t * (ind + 1) + key + ': ' + dump(v[k], ind + 1))
        lines.append(t * ind + '}')
        return '\n'.join(lines)
    if isinstance(v, list):
        if not v: return '[ ]'
        return '[\n' + '\n'.join(t * (ind + 1) + dump(x, ind + 1) for x in v) + '\n' + t * ind + ']'
    if isinstance(v, Raw): return str(v)
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, int): return str(v)
    if isinstance(v, float): return repr(v) + 'd'
    return q(v)
