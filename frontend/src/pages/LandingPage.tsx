import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { ShieldAlert, Activity, FileText, Camera, ShieldCheck } from 'lucide-react';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="px-8 py-6 flex items-center justify-between border-b">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-8 h-8 text-primary" />
          <span className="font-bold text-xl tracking-tight">SmartSurv AI</span>
        </div>
        <nav className="flex items-center gap-4">
          <Link to="/dashboard">
            <Button variant="ghost">Login</Button>
          </Link>
          <Link to="/dashboard">
            <Button>Get Started</Button>
          </Link>
        </nav>
      </header>
      
      <main className="flex-1 flex flex-col items-center justify-center text-center px-4 py-20 bg-gradient-to-b from-background to-accent/10">
        <div className="max-w-3xl space-y-8">
          <div className="inline-flex items-center rounded-full border px-3 py-1 text-sm font-semibold text-primary mb-4 bg-primary/10 border-primary/20">
            <ShieldCheck className="w-4 h-4 mr-2" />
            Next-Gen Security
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-foreground">
            AI-Powered Smart <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary to-blue-600">Surveillance System</span>
          </h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto leading-relaxed">
            Detect fire, smoke, and abnormal situations from images and videos using advanced AI-powered video analytics in real-time.
          </p>
          <div className="flex items-center justify-center gap-4 pt-4">
            <Link to="/dashboard">
              <Button size="lg" className="text-lg px-8 h-14 rounded-xl shadow-lg shadow-primary/25">View Dashboard</Button>
            </Link>
            <Button size="lg" variant="outline" className="text-lg px-8 h-14 rounded-xl">Learn More</Button>
          </div>
        </div>
      </main>

      <section className="py-24 px-8 bg-background">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="p-8 rounded-2xl border bg-card hover:border-primary/50 transition-colors shadow-sm">
              <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center mb-6">
                <Camera className="w-6 h-6 text-primary" />
              </div>
              <h3 className="text-xl font-bold mb-3">AI Analytics</h3>
              <p className="text-muted-foreground">State of the art YOLOv8 models analyze your feeds for immediate threat detection.</p>
            </div>
            <div className="p-8 rounded-2xl border bg-card hover:border-primary/50 transition-colors shadow-sm">
              <div className="w-12 h-12 rounded-lg bg-destructive/10 flex items-center justify-center mb-6">
                <Activity className="w-6 h-6 text-destructive" />
              </div>
              <h3 className="text-xl font-bold mb-3">Instant Alerts</h3>
              <p className="text-muted-foreground">Get notified the second fire, smoke, or hazards are detected in your surveillance footage.</p>
            </div>
            <div className="p-8 rounded-2xl border bg-card hover:border-primary/50 transition-colors shadow-sm">
              <div className="w-12 h-12 rounded-lg bg-green-500/10 flex items-center justify-center mb-6">
                <FileText className="w-6 h-6 text-green-500" />
              </div>
              <h3 className="text-xl font-bold mb-3">Incident Reports</h3>
              <p className="text-muted-foreground">Generate comprehensive PDF reports for every incident to maintain a secure audit trail.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default LandingPage;
