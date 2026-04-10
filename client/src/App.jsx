import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Shield, FileText, AlertTriangle, Download, Activity, Search,
  Clock, Target, Calendar, Server, ChevronDown, UploadCloud,
  CheckCircle, Lock, Menu, X, ArrowRight, BarChart2
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell, AreaChart, Area, LabelList
} from 'recharts';

// --- CONSTANTS & CONFIG ---
const API_URL = "http://localhost:5000"; 

const STEPS = [
  "Establishing Secure Connection",
  "Uploading Log Artifacts",
  "Parsing & Normalizing Data",
  "Running Signature Detection",
  "Heuristic Behavior Analysis",
  "Generating Forensic Reports"
];

const COLORS = {
  'Benign': '#10b981',
  'Brute Force': '#ef4444',
  'SQL Injection': '#f59e0b',
  'XSS': '#8b5cf6',
  'Nmap Scan': '#3b82f6',
  'Path Traversal': '#ec4899'
};

const App = () => {
  const [viewState, setViewState] = useState('hero');
  const [currentStep, setCurrentStep] = useState(0);
  const [file, setFile] = useState(null);
  const [data, setData] = useState(null);
  const [reports, setReports] = useState([]);
  const [filterType, setFilterType] = useState('All');
  const [timeSearch, setTimeSearch] = useState('');

  useEffect(() => {
    let interval;
    if (viewState === 'dashboard') {
      interval = setInterval(() => {
        axios.get(`${API_URL}/reports`)
          .then(res => setReports(res.data))
          .catch(err => console.error(err));
          
        axios.get(`${API_URL}/dashboard`)
          .then(res => {
            if (res.data && res.data.dashboard) {
              setData(res.data.dashboard);
            }
          })
          .catch(err => console.error('Dashboard data fetch error:', err));
      }, 3000);
    }
    return () => clearInterval(interval);
  }, [viewState]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const startAnalysis = async () => {
    if (!file) return;
    setViewState('processing');
    setCurrentStep(0);

    const stepInterval = setInterval(() => {
      setCurrentStep(prev => (prev < STEPS.length - 2 ? prev + 1 : prev));
    }, 800);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post(`${API_URL}/upload`, formData);
      clearInterval(stepInterval);
      setCurrentStep(STEPS.length - 1);
      setData(res.data.dashboard);
      setTimeout(() => { setViewState('dashboard'); }, 1000);
    } catch (error) {
      console.error("Upload failed", error);
      alert("Analysis failed. Please check the backend connection.");
      setViewState('hero');
      setCurrentStep(0);
      clearInterval(stepInterval);
    }
  };

  const chartData = data?.stats?.attack_dist ? Object.keys(COLORS).map(name => ({
    name,
    value: data.stats.attack_dist[name] || 0
  })).sort((a, b) => b.value - a.value) : [];

  const filteredLogs = data?.logs ? data.logs.filter(log => {
    const matchesType = filterType === 'All' || log.type === filterType;
    const matchesTime = log.time?.toLowerCase().includes(timeSearch.toLowerCase());
    return matchesType && matchesTime;
  }) : [];

  const renderContent = () => {
    switch (viewState) {
      case 'hero': return <HeroSection file={file} onFileChange={handleFileChange} onStart={startAnalysis} />;
      case 'processing': return <ProcessingStepper step={currentStep} />;
      case 'dashboard': return (
        <DashboardView
          data={data}
          chartData={chartData}
          reports={reports}
          filterType={filterType}
          setFilterType={setFilterType}
          timeSearch={timeSearch}
          setTimeSearch={setTimeSearch}
          filteredLogs={filteredLogs}
          reset={() => {
            setViewState('hero');
            setFile(null);
            setData(null);
          }}
        />
      );
      default: return null;
    }
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 font-sans selection:bg-blue-500/30">
      <Navbar viewState={viewState} reset={() => setViewState('hero')} />
      <main className="pt-20 pb-10 px-4 md:px-8 max-w-7xl mx-auto">
        {renderContent()}
      </main>
    </div>
  );
};

// --- COMPONENTS ---

const Navbar = ({ viewState, reset }) => (
  <nav className="fixed top-0 left-0 right-0 h-16 bg-neutral-950/90 backdrop-blur-md border-b border-neutral-800 z-50 flex items-center justify-between px-6 lg:px-12">
    <div className="flex items-center gap-3 cursor-pointer group" onClick={reset}>
      <div className="flex flex-col justify-center">
        <h1 className="text-sm font-bold text-neutral-100 tracking-wide leading-none">
          CYBER<span className="text-white">FORENSIC</span>
        </h1>
        <p className="text-[9px] text-neutral-500 font-mono tracking-widest uppercase mt-1 group-hover:text-neutral-400 transition-colors">Unit: SecOps-01</p>
      </div>
    </div>
    <div className="hidden md:flex items-center bg-neutral-900 p-1 rounded-lg border border-neutral-800">
      {['hero', 'processing', 'dashboard'].map((state, idx) => (
        <div key={state} className={`px-6 py-1.5 rounded-md text-xs font-medium transition-all duration-300 ${viewState === state ? 'bg-neutral-800 text-white shadow-sm' : 'text-neutral-500'}`}>
          {['Upload', 'Analysis', 'Report'][idx]}
        </div>
      ))}
    </div>
    <div className="flex items-center gap-2 px-3 py-1.5 bg-neutral-900/50 rounded border border-neutral-800">
      <Lock size={12} className="text-neutral-400" />
      <span className="text-[10px] text-neutral-400 font-mono uppercase tracking-wider">Environment: <span className="text-emerald-500 font-bold">Secure</span></span>
    </div>
  </nav>
);

const HeroSection = ({ file, onFileChange, onStart }) => (
  <div className="flex flex-col items-center justify-center min-h-[80vh] animate-fade-in-up">
    <div className="text-center space-y-4 max-w-2xl mb-10">
      <div className="inline-flex items-center justify-center p-2 bg-cyan-500/10 rounded-full mb-4 ring-1 ring-cyan-500/20"><Activity className="w-6 h-6 text-cyan-400" /></div>
      <h2 className="text-4xl md:text-5xl font-extrabold text-white tracking-tight">Next-Gen <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">Log Forensics</span></h2>
      <p className="text-slate-400 text-lg">Upload your server logs. AI-driven agents detect threats in seconds.</p>
    </div>
    <div className="w-full max-w-xl bg-slate-900/50 border border-dashed border-slate-700 rounded-2xl p-10 text-center hover:border-cyan-500/50 hover:bg-slate-900 transition-all duration-300 group">
      <input type="file" id="fileInput" className="hidden" onChange={onFileChange} />
      {!file ? (
        <label htmlFor="fileInput" className="cursor-pointer flex flex-col items-center gap-4">
          <div className="p-4 bg-slate-800 rounded-full group-hover:scale-110 transition-transform duration-300"><UploadCloud className="w-10 h-10 text-slate-400 group-hover:text-cyan-400 transition-colors" /></div>
          <div><p className="text-white font-medium text-lg">Click to upload log file</p><p className="text-slate-500 text-sm mt-1">.log, .txt, .json</p></div>
        </label>
      ) : (
        <div className="flex flex-col items-center gap-6">
          <div className="flex items-center gap-3 bg-slate-800 px-4 py-3 rounded-lg border border-slate-700">
            <FileText className="text-cyan-400" /><span className="text-slate-200 font-mono text-sm">{file.name}</span>
          </div>
          <button onClick={onStart} className="group relative inline-flex items-center justify-center px-8 py-3 font-semibold text-white bg-cyan-600 rounded-lg hover:bg-cyan-500 transition-all duration-200">
            Start Investigation <ArrowRight className="ml-2 w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </button>
        </div>
      )}
    </div>
  </div>
);

const ProcessingStepper = ({ step }) => (
  <div className="flex flex-col items-center justify-center min-h-[70vh] w-full max-w-3xl mx-auto">
    <div className="w-full space-y-8 text-center">
      <div className="inline-block relative"><Activity className="w-12 h-12 text-cyan-400 animate-pulse" /></div>
      <h3 className="mt-4 text-2xl font-bold text-white">Analyzing Log Artifacts</h3>
      <div className="bg-slate-900 rounded-xl border border-slate-800 p-8 shadow-2xl text-left space-y-6">
        {STEPS.map((label, index) => (
          <div key={index} className="flex items-center gap-4">
            <div className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${index < step ? 'bg-emerald-500 border-emerald-500' : index === step ? 'border-cyan-500 animate-pulse' : 'border-slate-700 bg-slate-800'}`}>
              {index < step && <CheckCircle className="w-5 h-5 text-white" />}
              {index === step && <div className="w-2.5 h-2.5 bg-cyan-400 rounded-full animate-bounce" />}
            </div>
            <p className={`text-sm font-medium ${index < step ? 'text-slate-300' : index === step ? 'text-white' : 'text-slate-600'}`}>{label}</p>
          </div>
        ))}
      </div>
    </div>
  </div>
);

const DashboardView = ({ data, chartData, reports, filterType, setFilterType, timeSearch, setTimeSearch, filteredLogs, reset }) => {
  // Safety check for splitting and data existence
  if (!data || !data.stats) return <div className="p-20 text-center"><Activity className="animate-spin mx-auto mb-4" />Syncing Forensic Data...</div>;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <div><h2 className="text-2xl font-bold text-white">Investigation Results</h2><p className="text-slate-400 text-sm">Forensic Unit Active</p></div>
        <button onClick={reset} className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-sm rounded-lg border border-slate-700 transition">New Analysis</button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Total Logs" value={data.stats.total_logs?.toLocaleString() || "0"} icon={<FileText className="text-blue-400"/>} />
        <StatCard title="Unique IPs" value={data.stats.unique_ips?.toLocaleString() || "0"} icon={<Server className="text-emerald-400"/>} />
        <StatCard title="Time Range" value={data.stats.time_range || "N/A"} icon={<Clock className="text-purple-400"/>} isText />
        <StatCard title="Threats Detected" value={chartData.reduce((acc, curr) => curr.name !== 'Benign' ? acc + curr.value : acc, 0).toLocaleString()} icon={<AlertTriangle className="text-red-500"/>} highlight />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="col-span-1 xl:col-span-3 bg-neutral-900 p-6 rounded-xl border border-neutral-800">
           <h3 className="text-lg font-semibold text-white flex items-center gap-2 mb-4"><BarChart2 className="w-5 h-5 text-cyan-400" /> AI Traffic Analysis</h3>
           <div className="w-full h-64 bg-neutral-800 rounded-lg overflow-hidden border border-neutral-700 flex items-center justify-center">
             <img src={`${API_URL}/download/viz_requests_per_hour.png?t=${Date.now()}`} alt="Traffic Graph" className="h-full object-contain" onError={(e) => { e.target.style.display = 'none'; }} />
           </div>
        </div>

        <div className="col-span-1 xl:col-span-2 bg-white p-6 rounded-xl border border-neutral-200">
          <h3 className="text-lg font-semibold text-neutral-900 mb-6 flex items-center gap-2"><Target className="w-5 h-5 text-blue-600"/> Vector Distribution</h3>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" stroke="#6b7280" fontSize={11} axisLine={false} tickLine={false} />
                <YAxis stroke="#6b7280" fontSize={11} axisLine={false} tickLine={false} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                  {chartData.map((entry, index) => <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#64748b'} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="col-span-1 space-y-6">
          <div className="bg-neutral-900 p-6 rounded-xl border border-neutral-700 relative overflow-hidden">
            <h3 className="text-neutral-400 text-xs font-bold uppercase mb-3 flex items-center gap-2"><Activity size={14} className="text-red-400"/> Peak Window</h3>
            <div className="text-4xl font-bold text-white mb-4">{data.stats.peak_insight?.time?.split(':')[0] || "N/A"}:00</div>
            <div className="text-sm text-neutral-500">Offender: <span className="text-blue-300 font-mono">{data.stats.peak_insight?.top_ip || "None"}</span></div>
          </div>
          <div className="bg-neutral-900 p-6 rounded-xl border border-neutral-800 h-[200px] flex flex-col">
            <h3 className="text-sm font-bold text-white mb-4 uppercase flex items-center gap-2"><FileText size={16} className="text-emerald-400"/> Artifacts</h3>
            <div className="flex-1 overflow-y-auto space-y-2">
              {reports.map((report, idx) => (
                <a key={idx} href={`${API_URL}/download/${report}`} target="_blank" rel="noreferrer" className="flex items-center justify-between p-2 rounded bg-neutral-800 hover:bg-neutral-700 transition-all text-xs">
                  <span className="truncate w-40">{report}</span><Download size={14} className="text-emerald-400" />
                </a>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="col-span-1 bg-neutral-900 p-6 rounded-xl border border-neutral-800">
           <h3 className="text-white text-lg font-semibold mb-4 flex items-center gap-2"><Target className="text-red-500" size={18}/> High Value Targets</h3>
           <div className="space-y-3">
             {data.stats.top_ips?.map((item, index) => (
               <div key={index} className="bg-neutral-800/50 p-3 rounded-lg border border-neutral-700/50">
                 <div className="flex justify-between items-center mb-1">
                   <span className="text-blue-400 font-mono font-bold text-sm">{item.ip}</span>
                   <span className="text-[10px] uppercase font-bold px-1.5 py-0.5 rounded bg-red-500/10 text-red-400">{item.type}</span>
                 </div>
                 <div className="text-[10px] text-neutral-500 flex justify-between">
                   <span>{item.last_seen?.includes(' ') ? item.last_seen.split(' ')[1] : item.last_seen}</span>
                   <span className="text-neutral-300 font-bold">{item.count} reqs</span>
                 </div>
               </div>
             ))}
           </div>
        </div>
        <div className="col-span-1 xl:col-span-2 bg-neutral-900 p-6 rounded-xl border border-neutral-800">
           <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2"><Search className="text-blue-400" size={18}/> Deep Inspection</h3>
           <div className="overflow-x-auto">
             <table className="w-full text-left text-[11px] font-mono">
               <thead className="bg-neutral-800 text-neutral-400 uppercase">
                 <tr><th className="p-2">Time</th><th className="p-2">IP</th><th className="p-2">Type</th><th className="p-2">Payload</th></tr>
               </thead>
               <tbody className="divide-y divide-neutral-800">
                 {filteredLogs.slice(0, 50).map((log, idx) => (
                   <tr key={idx} className="hover:bg-neutral-800/50">
                     <td className="p-2 text-neutral-500">{log.time}</td>
                     <td className="p-2 text-blue-300">{log.ip}</td>
                     <td className="p-2 font-bold" style={{ color: COLORS[log.type] || '#fff' }}>{log.type}</td>
                     <td className="p-2 text-neutral-400 truncate max-w-[200px]">{log.request}</td>
                   </tr>
                 ))}
               </tbody>
             </table>
           </div>
        </div>
      </div>
    </div>
  );
};

const StatCard = ({ title, value, icon, isText, highlight }) => (
  <div className={`p-5 rounded-xl border flex items-center gap-4 transition-all hover:-translate-y-1 ${highlight ? 'bg-gradient-to-r from-red-950/30 to-neutral-900 border-red-500/20' : 'bg-neutral-900 border-neutral-800'}`}>
    <div className={`p-3 rounded-lg ${highlight ? 'bg-red-500/10' : 'bg-neutral-800'}`}>{icon}</div>
    <div><p className="text-neutral-500 text-[10px] uppercase font-bold tracking-wider">{title}</p><p className={`font-bold text-white ${isText ? 'text-[11px] mt-1' : 'text-xl'}`}>{value}</p></div>
  </div>
);

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) return (
    <div className="bg-white border p-3 rounded shadow-lg"><p className="text-neutral-900 text-xs font-bold mb-1">{label}</p><p className="text-xs text-blue-600">{payload[0].value.toLocaleString()} Incidents</p></div>
  );
  return null;
};

export default App;