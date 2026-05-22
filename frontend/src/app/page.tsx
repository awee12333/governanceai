export default function Dashboard() {
  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Governance Dashboard</h1>
        <span className="text-sm text-slate-400">AI-powered proposal analysis</span>
      </header>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard label="Active Proposals" value="6" color="blue" />
        <StatCard label="Analyzed" value="48" color="emerald" />
        <StatCard label="DAOs Tracked" value="6" color="violet" />
        <StatCard label="Tokens Today" value="3.1M" color="amber" />
      </div>
      <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
        <h2 className="text-lg font-semibold mb-4">Recent Proposals</h2>
        <div className="space-y-3">
          <ProposalRow id="AAVE-123" dao="Aave" title="Increase USDC supply cap to 2B" rec="for" impact="medium" />
          <ProposalRow id="UNI-45" dao="Uniswap" title="Deploy Uniswap V3 on Base" rec="for" impact="low" />
          <ProposalRow id="MKR-89" dao="MakerDAO" title="Onboard RWA-015 (US Treasury Bills)" rec="for" impact="high" />
          <ProposalRow id="COMP-201" dao="Compound" title="Reduce COMP rewards by 30%" rec="against" impact="high" />
          <ProposalRow id="ARB-67" dao="Arbitrum" title="Fund Gaming Catalyst Program (50M ARB)" rec="abstain" impact="medium" />
          <ProposalRow id="ENS-12" dao="ENS" title="Extend .eth registration to 10 years" rec="for" impact="low" />
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
          <h2 className="text-lg font-semibold mb-4">Vote Distribution</h2>
          <div className="space-y-3">
            {[{label:"For",pct:62,color:"bg-emerald-500"},{label:"Against",pct:28,color:"bg-red-500"},{label:"Abstain",pct:10,color:"bg-amber-500"}].map(v=>(
              <div key={v.label}>
                <div className="flex justify-between text-sm mb-1"><span className="text-slate-300">{v.label}</span><span className="text-slate-400">{v.pct}%</span></div>
                <div className="h-2 bg-slate-800 rounded-full"><div className={`h-2 ${v.color} rounded-full`} style={{width:`${v.pct}%`}} /></div>
              </div>
            ))}
          </div>
        </div>
        <div className="bg-slate-900 rounded-xl border border-slate-700 p-6">
          <h2 className="text-lg font-semibold mb-4">Top Delegates</h2>
          <div className="space-y-2">
            {[{addr:"0xAaveWhale",dao:"Aave",power:"580K"},{addr:"0xUniGov",dao:"Uniswap",power:"4.2M"},{addr:"0xCompGov",dao:"Compound",power:"320K"}].map(d=>(
              <div key={d.addr} className="flex items-center justify-between p-2 rounded bg-slate-800/50">
                <div><span className="font-mono text-sm text-slate-300">{d.addr}</span><span className="text-xs text-slate-500 ml-2">{d.dao}</span></div>
                <span className="text-sm text-blue-400">{d.power}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
function StatCard({label,value,color}:{label:string;value:string;color:string}) {
  const c:Record<string,string> = {blue:"text-blue-400 border-blue-500/30",emerald:"text-emerald-400 border-emerald-500/30",violet:"text-violet-400 border-violet-500/30",amber:"text-amber-400 border-amber-500/30"};
  return (<div className={`bg-slate-900 rounded-xl border ${c[color]} p-4`}><p className="text-sm text-slate-400">{label}</p><p className={`text-2xl font-bold mt-1 ${c[color].split(" ")[0]}`}>{value}</p></div>);
}
function ProposalRow({id,dao,title,rec,impact}:{id:string;dao:string;title:string;rec:string;impact:string}) {
  const rc:Record<string,string> = {for:"text-emerald-400 bg-emerald-500/20",against:"text-red-400 bg-red-500/20",abstain:"text-amber-400 bg-amber-500/20"};
  const ic:Record<string,string> = {high:"text-red-400",medium:"text-amber-400",low:"text-emerald-400"};
  return (
    <div className="flex items-center gap-4 p-3 rounded-lg bg-slate-800/50">
      <span className="text-xs font-mono text-slate-500 w-20">{id}</span>
      <span className="text-sm text-slate-400 w-20">{dao}</span>
      <span className="text-sm text-slate-200 flex-1">{title}</span>
      <span className={`px-2 py-0.5 rounded text-xs font-medium ${rc[rec]}`}>{rec.toUpperCase()}</span>
      <span className={`text-xs ${ic[impact]}`}>{impact}</span>
    </div>
  );
}