#!/usr/bin/env python3
"""Replace the EXEC CICS blocks of the CardDemo MQ programs with CALLs to recording stubs (cobol/mqstub/mqstub.cob).

Only the four command shapes used by app/app-vsam-mq/cbl/*.cbl are supported; anything else aborts, so a new
legacy commit cannot be silently mistranslated. Fixed-format columns are preserved (1-6 sequence, 7 indicator,
8-72 code). Business logic outside the EXEC CICS blocks is left byte-for-byte unchanged.

Usage: cics_prep.py <in.cbl> <out.cbl>   -> prints one line per replaced block (line number, command, replacement)
"""
import re, sys

RESP = {'NORMAL': '0', 'NOTFND': '13'}


def translate(block):
    b = ' '.join(block.split()).upper()
    m = re.match(r'EXEC CICS RETRIEVE INTO\((\S+)\) RESP\((\S+)\) RESP2\((\S+)\) END-EXEC', b)
    if m:
        return f"CALL 'CICSRETR' USING {m.group(1)} {m.group(2)} {m.group(3)}"
    if re.match(r'EXEC CICS SYNCPOINT END-EXEC', b):
        return "CALL 'CICSSYNC'"
    m = re.match(r'EXEC CICS READ DATASET \((\S+)\) RIDFLD \((\S+)\) KEYLENGTH \(.*?\) INTO \((\S+)\) LENGTH \(.*?\) RESP \((\S+)\) RESP2 \((\S+)\) END-EXEC', b)
    if m:
        return f"CALL 'CICSREAD' USING {m.group(2)} {m.group(3)} {m.group(4)} {m.group(5)}"
    if re.match(r'EXEC CICS RETURN END-EXEC', b):
        return 'CONTINUE'
    sys.exit(f'cics_prep: unsupported EXEC CICS block: {b}')


def main(src, dst):
    lines = open(src, encoding='latin-1').read().split('\n')
    out, i, log = [], 0, []
    while i < len(lines):
        ln = lines[i]
        code = ln[6:72] if len(ln) > 6 else ''
        if len(ln) > 6 and ln[6] not in '*/' and 'EXEC CICS' in code.upper():
            start, block = i, []
            while True:
                c = lines[i][7:72] if len(lines[i]) > 7 else ''
                block.append(c)
                if 'END-EXEC' in c.upper():
                    break
                i += 1
            text = ' '.join(block)
            trail = '.' if re.search(r'END-EXEC\s*\.', text, re.I) else ''
            text = re.sub(r'END-EXEC\s*\.', 'END-EXEC', text, flags=re.I)
            rep = translate(text[text.upper().index('EXEC CICS'):])
            cur = ' ' * 11                      # wrap the replacement inside columns 12-72
            for tok in (rep + trail).split(' '):
                if len(cur) + len(tok) + 1 > 72:
                    out.append(cur.rstrip()); cur = ' ' * 15
                cur += tok + ' '
            out.append(cur.rstrip())
            log.append(f'line {start + 1}: {" ".join(text.split())[:60]}... -> {rep}')
            i += 1
            continue
        for k, v in RESP.items():
            ln = re.sub(rf'DFHRESP\({k}\)', lambda m, v=v: v.ljust(len(m.group(0))), ln)  # keep columns 73-80 in place
        if 'DFHRESP(' in ln:
            sys.exit(f'cics_prep: unsupported DFHRESP at line {i + 1}')
        out.append(ln)
        i += 1
    open(dst, 'w', encoding='latin-1').write('\n'.join(out))
    print('\n'.join(log))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
