"""Chart colours for the signal rooms (Ako 22 Dec 2026): pale grey hollow candles + our red/green position tool, same as the YouTube charts.
Runs after the engine is downloaded. Changes colours only. If anything doesn't match, it leaves the engine as it was (a signal is never blocked)."""
import pathlib, sys
F = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/smc/mobile.html')
SWAP = [
 ("const UPB='#86b784',UPL='#43633f',DNB='#111111',DNL='#111111';", "const UPB='#ffffff',UPL='#a9acb3',DNB='#c9ccd2',DNL='#a9acb3';"),
 ("if(bull){X.strokeStyle=UPL;X.lineWidth=2;X.strokeRect(x-bw/2+1,y1+1,bw-2,Math.max(1,y2-y1-2));}", "{X.strokeStyle=bull?UPL:DNL;X.lineWidth=2;X.strokeRect(x-bw/2+1,y1+1,bw-2,Math.max(1,y2-y1-2));}"),
 ("tag(lc,bull?'#5f9a5c':'#111111','#fff',fmt(lc),S.countdown)", "tag(lc,'#787b86','#fff',fmt(lc),S.countdown)"),
 # position tool: flat pale red / pale green + thin entry line, exactly as in the videos (no darker patch, no coloured edges)
 ("X.fillStyle='rgb(206,235,230)';X.fillRect(x1,Math.min(yt,ye),x2-x1,Math.abs(ye-yt));", "X.fillStyle='rgb(210,237,232)';X.fillRect(x1,Math.min(yt,ye),x2-x1,Math.abs(ye-yt));"),
 ("if(inProfit){", "if(false){"),
 ("if(inLoss){", "if(false){"),
 ("X.fillStyle='#f23645';X.fillRect(x1,Math.round(ys)-1.5,x2-x1,3);X.fillStyle='#089981';X.fillRect(x1,Math.round(yt)-1.5,x2-x1,3);", ""),
 ("X.fillStyle='#7f7f7f';X.fillRect(x1,Math.round(ye)-1.5,x2-x1,3);", "X.fillStyle='#787b86';X.fillRect(x1,Math.round(ye)-1,x2-x1,2);"),
]
try:
    s = F.read_text(); n = [s.count(a) for a, _ in SWAP]
    if n == [1] * len(SWAP):
        for a, b in SWAP: s = s.replace(a, b)
        F.write_text(s); print('chart colours: new colours on')
    else: print('chart colours: engine looks different', n, '- left as it was')
except Exception as ex: print('chart colours: skipped,', ex)
