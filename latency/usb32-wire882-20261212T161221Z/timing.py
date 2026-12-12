from pathlib import Path
import runpy,struct,statistics,collections
p=runpy.run_path('tools/diag/dante-pcap-zeros.py')
base=4397264*88200+3092
flows=collections.defaultdict(dict)
for t,f,c in p['packets'](Path(__file__).with_name('combined.pcap')):
 src,dst,sp,dp,x=p['udp_payload'](f)
 s,n=struct.unpack('>II',x[1:9])
 k=s*88200+n-base
 flows[sp][k]=(round((t-1797092194)*1e6),x[9:])
for port,data in flows.items():
 print(port,[(k,v[0]) for k,v in data.items() if -64<=k<=160])
 if 0 in data:
  delta=[b[0]-a[0] for a,b in zip(data.values(),list(data.values())[1:])]
  print('TX interval median, max, event',statistics.median(delta),max(delta),data[0][0]-data[-32][0], 'nonzero samples', [sum(data[0][1][i:i+3]!=bytes(3) for i in range(3*c,384,12)) for c in range(4)])
for port in [53000,49300,60830,37729]:
 d=flows[port]
 phase={k:t-k*1e6/88200 for k,(t,x) in d.items()}
 med=statistics.median(phase.values())
 print(port,'phase relative to median (us), event, max, peak position, samples >=event',round(phase[0]-med,1),round(max(phase.values())-med,1),max(phase,key=phase.get),sum(v>=phase[0] for v in phase.values()),len(phase))
for tx,c,rx,r in [(53000,1,61441,7),(53000,2,61442,0),(53000,3,61442,1)]+[(49300,i,61442,i+2) for i in range(4)]:
 def samples(port,ch,n):
  return {k+i:x[3*(i*n+ch):3*(i*n+ch+1)] for k,(_,x) in flows[port].items() if -320<=k<=512 for i in range(len(x)//(3*n))}
 a,b=samples(tx,c,4),samples(rx,r,8)
 diff=[i for i in range(-256,288) if a[i]!=b[i+128]]
 print(tx,c+1,rx,r+1,'diff',len(diff),diff[:1],diff[-1:],'rx zeros',sum(b[i+128]==bytes(3) for i in range(32)))
