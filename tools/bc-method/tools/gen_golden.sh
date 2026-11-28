#!/usr/bin/env bash
# gen_golden.sh <repo> <outdir> : generates the batch golden fixtures (READCARD, POSTTRAN, INTCALC) by running the original COBOL with GnuCOBOL.
# Prerequisites: cobc (GnuCOBOL 3.2.0 verified), python3. The repo is only read. Output: <outdir>/golden/** + MANIFEST.sha256
set -uo pipefail
REPO=$(readlink -f "$1"); OUT=$(readlink -f "$2"); T=$(dirname "$(readlink -f "$0")"); A=$REPO/app
W=$OUT/work; G=$OUT/golden; rm -rf "$OUT"; mkdir -p "$W" "$G"/{cards,batch}; cd "$W"
q() { grep -v -E 'libxml' || true; }                      # R-mask: runtime noise on stderr
build() { cobc -x -fsign=EBCDIC -I "$A/cpy" -o "$1" "${@:2}" 2>&1 | q | grep -i error || true; }
tpl() { sed "s/@RECLEN@/$3/;s/@KEYLEN@/$4/;s/@RESTLEN@/$(( $3 - $4 ))/" "$T/cobol/$2.tpl" > "$1.cob"; cobc -x -o "$1" "$1.cob" 2>&1 | q | grep -i error || true; }
# 1) fixed-record inputs from the ASCII fixtures (mixed CRLF/LF normalized; xref/discgrp padded to RECORDSIZE)
python3 - "$A/data/ASCII" <<'PY'
import sys; d=sys.argv[1]+'/'
def pad(n,r): return [l.rstrip('\r\n').ljust(r) for l in open(d+n,encoding='latin-1')]
for n,r,o in [('acctdata.txt',300,'acct.in'),('carddata.txt',150,'card.in'),('cardxref.txt',50,'xref.in'),('tcatbal.txt',50,'tcat.in'),('discgrp.txt',50,'disc.in')]:
    open(o,'w',encoding='latin-1').write('\n'.join(pad(n,r))+'\n')
open('dalytran.dat','w',encoding='latin-1').write(''.join(pad('dailytran.txt',350)))
PY
# 2) loader (LINE SEQUENTIAL -> INDEXED) and dumper (INDEXED -> LINE SEQUENTIAL)
tpl ld_acct loader 300 11; tpl ld_card loader 150 16; tpl ld_tcat loader 50 17; tpl ld_disc loader 50 16
cp "$T/cobol/loader_xrefalt.cob" ld_xref.cob; cobc -x -o ld_xref ld_xref.cob 2>&1 | q | grep -i error || true
tpl dp_acct dump 300 11; tpl dp_tran dump 350 16; tpl dp_tcat dump 50 17
for x in acct card tcat disc xref; do DD_INF=$PWD/$x.in DD_OUTF=$PWD/$x.dat ./ld_$x 2>&1 | q; done
sha256sum acct.in card.in xref.in tcat.in disc.in dalytran.dat > "$G/INPUTS.sha256"
# 3) READCARD (CBACT02C)
build CBACT02C "$A/cbl/CBACT02C.cbl" "$T/cobol/ceestub.cob"
DD_CARDFILE=$PWD/card.dat ./CBACT02C 2>&1 | q > "$G/cards/READCARD.stdout.txt"
# 4) POSTTRAN (CBTRN02C)
build CBTRN02C "$A/cbl/CBTRN02C.cbl" "$T/cobol/ceestub.cob"
DD_TRANFILE=$PWD/tran.dat DD_DALYTRAN=$PWD/dalytran.dat DD_XREFFILE=$PWD/xref.dat DD_DALYREJS=$PWD/rejs.dat DD_ACCTFILE=$PWD/acct.dat DD_TCATBALF=$PWD/tcat.dat ./CBTRN02C 2>&1 | q > "$G/batch/POSTTRAN.stdout.txt"; echo "RETURN-CODE=${PIPESTATUS[0]}" > "$G/batch/POSTTRAN.rc.txt"
cp rejs.dat "$G/batch/POSTTRAN.DALYREJS.dat"
DD_INF=$PWD/tran.dat DD_OUTF=$PWD/tran.txt ./dp_tran 2>&1 | q; DD_INF=$PWD/acct.dat DD_OUTF=$PWD/acct.after.txt ./dp_acct 2>&1 | q; DD_INF=$PWD/tcat.dat DD_OUTF=$PWD/tcat.after.txt ./dp_tcat 2>&1 | q
python3 "$T/mask.py" --reclen 350 --mask 304:26 < tran.txt > "$G/batch/POSTTRAN.TRANSACT.masked.txt"       # TRAN-PROC-TS (CBTRN02C.cbl:693 FUNCTION CURRENT-DATE)
cp acct.after.txt "$G/batch/POSTTRAN.ACCTFILE.after.txt"; cp tcat.after.txt "$G/batch/POSTTRAN.TCATBALF.after.txt"
# 5) INTCALC (CBACT04C) with a driver that passes the PARM '2022071800' (INTCALC.jcl STEP15)
build CBACT04C "$T/cobol/drv_cbact04c.cob" "$A/cbl/CBACT04C.cbl" "$T/cobol/ceestub.cob"
DD_TCATBALF=$PWD/tcat.dat DD_XREFFILE=$PWD/xref.dat DD_ACCTFILE=$PWD/acct.dat DD_DISCGRP=$PWD/disc.dat DD_TRANSACT=$PWD/systran.dat ./CBACT04C 2>&1 | q > "$G/batch/INTCALC.stdout.txt"; echo "RETURN-CODE=${PIPESTATUS[0]}" > "$G/batch/INTCALC.rc.txt"
python3 - <<'PY'
d=open('systran.dat','rb').read().decode('latin-1'); open('systran.txt','w',encoding='latin-1').write('\n'.join(d[i:i+350] for i in range(0,len(d),350))+'\n')
PY
python3 "$T/mask.py" --reclen 350 --mask 278:26 --mask 304:26 < systran.txt > "$G/batch/INTCALC.SYSTRAN.masked.txt"   # TRAN-ORIG-TS/TRAN-PROC-TS (CBACT04C.cbl:614 CURRENT-DATE)
DD_INF=$PWD/acct.dat DD_OUTF=$PWD/acct.int.txt ./dp_acct 2>&1 | q; cp acct.int.txt "$G/batch/INTCALC.ACCTFILE.after.txt"
( cd "$G" && find . -type f ! -name MANIFEST.sha256 | sort | xargs sha256sum > MANIFEST.sha256 )
{ echo "cobc: $(cobc --version | head -1)"; echo "repo_commit: $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo n/a)"; } > "$G/ENV.txt"
cat "$G/MANIFEST.sha256"
