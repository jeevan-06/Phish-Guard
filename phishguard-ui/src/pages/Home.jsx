import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ShieldAlert, Mail, Layers, Activity, Target, Box, ShieldCheck } from 'lucide-react';
import CountUp from '../components/react-bits/CountUp';
import LightRays from '../components/react-bits/LightRays';

export default function Home() {
  const navigate = useNavigate();

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', position: 'relative', overflowX: 'hidden', backgroundColor: '#050505', minHeight: '100vh', paddingBottom: '100px' }}>
      
      {/* Background LightRays */}
      <div style={{ position: 'absolute', inset: 0, zIndex: 0, pointerEvents: 'none' }}>
        <LightRays
          raysOrigin="top-center"
          raysColor="#ff4fd8"
          raysSpeed={1.5}
          lightSpread={1.0}
          rayLength={1.5}
          followMouse={true}
          mouseInfluence={0.1}
          noiseAmount={0.1}
          distortion={0.05}
        />
      </div>

      <div style={{ position: 'relative', zIndex: 10, display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: '60px' }}>
        
        {/* Typography */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.8 }} style={{ textAlign: 'center', marginBottom: '20px' }}>
          <h1 style={{ fontSize: '64px', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.1, color: '#ffffff' }}>
            Detect. <span style={{ background: 'linear-gradient(to right, #ff4fd8, #8b5cf6)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Explain. Protect.</span>
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '20px', marginTop: '16px', fontWeight: 400 }}>
            AI-powered phishing detection with<br/>explainable machine learning.
          </p>
        </motion.div>


        {/* Statistics Strip */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.6, duration: 0.8 }}
          style={{ display: 'flex', gap: '64px', marginTop: '20px', borderTop: '1px solid rgba(255,255,255,0.05)', borderBottom: '1px solid rgba(255,255,255,0.05)', padding: '24px 0', width: '80%', maxWidth: '1000px', justifyContent: 'center', flexWrap: 'wrap' }}
        >
          <StatItem icon={<Target size={24} color="var(--accent-pink)" />} value="98.7%" label="Accuracy" />
          <StatItem icon={<Box size={24} color="var(--accent-purple)" />} value="52" label="ML Features" />
          <StatItem icon={<ShieldCheck size={24} color="var(--accent-purple)" />} value="VirusTotal" label="Integrated" />
          <StatItem icon={<Layers size={24} color="var(--accent-purple)" />} value="1000" label="Bulk Scan Limit" />
        </motion.div>

        {/* 3D Perspective Feature Cards */}
        <div style={{ marginTop: '80px', width: '100%', perspective: '1200px', display: 'flex', justifyContent: 'center' }}>
          <motion.div 
            initial={{ opacity: 0, rotateX: 40, y: 150 }}
            animate={{ opacity: 1, rotateX: 10, y: 0 }}
            transition={{ delay: 0.9, duration: 1.2, ease: "easeOut" }}
            style={{ display: 'flex', gap: '24px', transformStyle: 'preserve-3d', padding: '0 20px', maxWidth: '1400px', width: '100%' }}
          >
            <FeatureCard 
              title="URL Scanner" 
              desc="Analyze suspicious URLs and get instant verdicts." 
              icon={<ShieldAlert size={20} />} 
              rotateY={15} 
              delay={1.0}
              onClick={() => navigate('/url-scanner')}
              mockup={
                <div style={{ background: '#0a0a0a', border: '1px solid #222', borderRadius: '8px', padding: '16px', marginTop: '16px', flex: 1 }}>
                  <div style={{ display: 'flex', gap: '8px', marginBottom: '24px' }}>
                    <div style={{ flex: 1, background: '#111', borderRadius: '4px', padding: '8px 12px', fontSize: '10px', color: '#666', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>https://suspicious-site.com</div>
                    <div style={{ background: 'rgba(255, 79, 216, 0.1)', color: '#ff4fd8', fontSize: '10px', padding: '8px 16px', borderRadius: '4px', fontWeight: 600 }}>Scan</div>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                    <div>
                      <div style={{ fontSize: '10px', color: '#666' }}>Threat Score</div>
                      <div style={{ fontSize: '28px', color: '#ff4fd8', fontWeight: 700 }}>94<span style={{ fontSize: '14px', color: '#666' }}>/100</span></div>
                    </div>
                    <div style={{ width: '48px', height: '48px', borderRadius: '50%', border: '4px solid #ff4fd8', borderLeftColor: '#333', transform: 'rotate(45deg)' }} />
                  </div>
                </div>
              }
            />
            
            <FeatureCard 
              title="Email Scanner" 
              desc="Upload EML files and detect phishing threats." 
              icon={<Mail size={20} />} 
              rotateY={5} 
              delay={1.1}
              onClick={() => navigate('/email-scanner')}
              mockup={
                <div style={{ background: '#0a0a0a', border: '1px solid #222', borderRadius: '8px', padding: '16px', marginTop: '16px', flex: 1 }}>
                  <div style={{ border: '1px dashed #333', borderRadius: '6px', padding: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                      <div style={{ background: '#222', padding: '6px', borderRadius: '4px' }}><Mail size={12} color="#fff" /></div>
                      <div>
                        <div style={{ fontSize: '12px', color: '#ccc' }}>invoice.eml</div>
                        <div style={{ fontSize: '10px', color: '#666' }}>2.4 MB</div>
                      </div>
                    </div>
                    <div style={{ background: 'rgba(139, 92, 246, 0.1)', color: '#8b5cf6', fontSize: '10px', padding: '6px 12px', borderRadius: '4px' }}>Upload</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '10px', color: '#666' }}>Risk Score</div>
                    <div style={{ fontSize: '20px', color: '#ff4fd8', fontWeight: 600 }}>High Risk</div>
                    <div style={{ width: '100%', height: '4px', background: '#222', borderRadius: '2px', marginTop: '8px', overflow: 'hidden' }}>
                      <div style={{ width: '80%', height: '100%', background: '#ff4fd8' }} />
                    </div>
                  </div>
                </div>
              }
            />

            <FeatureCard 
              title="Bulk Scanner" 
              desc="Scan up to 1000 URLs in a single upload." 
              icon={<Layers size={20} />} 
              rotateY={-5} 
              delay={1.2}
              onClick={() => navigate('/bulk-scanner')}
              mockup={
                <div style={{ background: '#0a0a0a', border: '1px solid #222', borderRadius: '8px', padding: '16px', marginTop: '16px', flex: 1 }}>
                  <div style={{ border: '1px dashed #333', borderRadius: '6px', padding: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                      <div style={{ background: '#222', padding: '6px', borderRadius: '4px' }}><Layers size={12} color="#fff" /></div>
                      <div>
                        <div style={{ fontSize: '12px', color: '#ccc' }}>urls.csv</div>
                        <div style={{ fontSize: '10px', color: '#666' }}>245 KB</div>
                      </div>
                    </div>
                    <div style={{ background: 'rgba(139, 92, 246, 0.1)', color: '#8b5cf6', fontSize: '10px', padding: '6px 12px', borderRadius: '4px' }}>Upload</div>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                    <div>
                      <div style={{ fontSize: '10px', color: '#666' }}>Total</div>
                      <div style={{ fontSize: '18px', color: '#fff', fontWeight: 600 }}>1000</div>
                    </div>
                    <div>
                      <div style={{ fontSize: '10px', color: '#666' }}>Dangerous</div>
                      <div style={{ fontSize: '18px', color: '#ff4fd8', fontWeight: 600 }}>05</div>
                    </div>
                    <div style={{ display: 'flex', gap: '3px', alignItems: 'flex-end', height: '28px' }}>
                      {[6, 10, 14, 22, 18, 28].map((h, i) => (
                        <div key={i} style={{ width: '6px', height: `${h}px`, background: i === 5 ? '#ff4fd8' : '#8b5cf6', borderRadius: '1px' }} />
                      ))}
                    </div>
                  </div>
                </div>
              }
            />

            <FeatureCard 
              title="ML Model Status" 
              desc="View model performance and health metrics." 
              icon={<Activity size={20} />} 
              rotateY={-15} 
              delay={1.3}
              onClick={() => navigate('/model-status')}
              mockup={
                <div style={{ background: '#0a0a0a', border: '1px solid #222', borderRadius: '8px', padding: '16px', marginTop: '16px', flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end' }}>
                  <div style={{ fontSize: '10px', color: '#666', marginBottom: '4px' }}>Model Accuracy</div>
                  <div style={{ fontSize: '28px', color: '#fff', fontWeight: 600, marginBottom: '24px' }}>98.7%</div>
                  
                  {/* Fake Line Chart */}
                  <div style={{ position: 'relative', width: '100%', height: '50px' }}>
                    <svg viewBox="0 0 100 40" preserveAspectRatio="none" style={{ width: '100%', height: '100%', position: 'absolute' }}>
                      <path d="M0,30 Q10,10 20,25 T40,15 T60,20 T80,5 T100,10 L100,40 L0,40 Z" fill="rgba(139, 92, 246, 0.15)" />
                      <path d="M0,30 Q10,10 20,25 T40,15 T60,20 T80,5 T100,10" fill="none" stroke="#8b5cf6" strokeWidth="2" />
                    </svg>
                  </div>
                </div>
              }
            />
          </motion.div>
        </div>
      </div>
    </div>
  );
}

function StatItem({ icon, value, label }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
      <div style={{ padding: '8px', display: 'flex' }}>
        {icon}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column' }}>
        <span style={{ fontSize: '24px', fontWeight: 700, color: '#fff' }}>{value}</span>
        <span style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>{label}</span>
      </div>
    </div>
  );
}

function FeatureCard({ title, desc, icon, rotateY, delay, mockup, onClick }) {
  return (
    <motion.div
      whileHover={{ y: -10, rotateY: 0, zIndex: 20, scale: 1.02, boxShadow: '0 30px 60px rgba(168, 85, 247, 0.2)' }}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
      onClick={onClick}
      style={{
        flex: 1,
        minWidth: '280px',
        background: 'linear-gradient(180deg, rgba(20,20,20,0.8) 0%, rgba(5,5,5,0.9) 100%)',
        backdropFilter: 'blur(10px)',
        border: '1px solid rgba(168, 85, 247, 0.3)',
        borderTopColor: 'rgba(255, 79, 216, 0.5)',
        borderRadius: '16px',
        padding: '24px',
        cursor: 'pointer',
        boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
        display: 'flex',
        flexDirection: 'column',
        transform: `rotateY(${rotateY}deg)`,
        transition: 'transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
        position: 'relative',
        overflow: 'hidden'
      }}
    >
      {/* Top ambient glow */}
      <div style={{ position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)', width: '100px', height: '100px', background: 'radial-gradient(circle, rgba(168, 85, 247, 0.2) 0%, transparent 70%)', pointerEvents: 'none' }} />
      
      <div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
          <div style={{ background: 'linear-gradient(135deg, #ff4fd8, #8b5cf6)', padding: '10px', borderRadius: '50%', display: 'flex', color: 'white', boxShadow: '0 0 15px rgba(255, 79, 216, 0.4)' }}>
            {icon}
          </div>
          <h3 style={{ fontSize: '18px', fontWeight: 600, color: '#fff' }}>{title}</h3>
        </div>
        <p style={{ fontSize: '13px', color: '#a1a1aa', lineHeight: 1.5 }}>{desc}</p>
      </div>

      {mockup}

      <div style={{ alignSelf: 'flex-end', marginTop: '16px', width: '32px', height: '32px', borderRadius: '50%', background: 'linear-gradient(135deg, #ff4fd8, #8b5cf6)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: '16px', boxShadow: '0 0 10px rgba(255, 79, 216, 0.4)' }}>
        →
      </div>
    </motion.div>
  );
}
