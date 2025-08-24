import React, { useState, useRef } from 'react';
import { Upload, Mic, MicOff, FileAudio, Loader2, Download, Copy, Volume2, Activity, Globe2 } from 'lucide-react';
import './App.css';

const TranscriptionApp = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioFile, setAudioFile] = useState(null);
  const [transcription, setTranscription] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [progress, setProgress] = useState(0);
  const [audioUrl, setAudioUrl] = useState('');
  const [segments, setSegments] = useState([]);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const fileInputRef = useRef(null);
  const audioRef = useRef(null);
  const API_URL = 'http://localhost:8000';

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        const audioFile = new File([audioBlob], 'recording.wav', { type: 'audio/wav' });
        setAudioFile(audioFile);
        setAudioUrl(URL.createObjectURL(audioBlob));
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setError('');
    } catch (err) {
      setError('Микрофонга рухсат берилмади');
      console.error(err);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (file.size > 50 * 1024 * 1024) {
        setError('Файл жуда катта (максимум 50 МБ)');
        return;
      }
      setAudioFile(file);
      setAudioUrl(URL.createObjectURL(file));
      setError('');
    }
  };

  const transcribeAudio = async () => {
    if (!audioFile) {
      setError('Илтимос, аудио ёзинг ёки файл юкланг');
      return;
    }

    setIsLoading(true);
    setError('');
    setProgress(0);

    const formData = new FormData();
    formData.append('file', audioFile);
    formData.append('language', 'uz'); // Узбекский по умолчанию

    try {
      setProgress(30);
      const response = await fetch(`${API_URL}/api/transcribe`, {
        method: 'POST',
        body: formData
      });

      setProgress(70);
      const data = await response.json();
      
      if (data.success) {
        setTranscription(data.result.text);
        setSegments(data.result.segments || []);
        setProgress(100);
      } else {
        throw new Error(data.detail || 'Транскрипция хатоси');
      }
    } catch (err) {
      setError(`Хато: ${err.message}`);
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(transcription);
    // Временное уведомление
    const btn = document.querySelector('.copy-btn');
    if (btn) {
      btn.textContent = 'Нусха олинди!';
      setTimeout(() => {
        btn.textContent = '';
      }, 2000);
    }
  };

  const downloadTranscription = () => {
    const element = document.createElement('a');
    const file = new Blob([transcription], { type: 'text/plain;charset=utf-8' });
    element.href = URL.createObjectURL(file);
    element.download = 'transcription.txt';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo-section">
            <Activity className="logo-icon" size={32} />
            <div>
              <h1 className="logo-title">HokimiyatAI</h1>
              <p className="logo-subtitle">Transcription System</p>
            </div>
          </div>
          <div className="header-info">
            <Globe2 size={20} />
            <span>O'zbek • Русский • English</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="main-content">
        <div className="content-wrapper">
          {/* Title Section */}
          <div className="title-section">
            <h2 className="main-title">Ovozli yozuvlarni matnga aylantiring</h2>
            <p className="main-subtitle">
              Узбек, рус ва инглиз тилларидаги аудиони юқори аниқликда транскрипция қилинг
            </p>
          </div>

          {/* Main Grid */}
          <div className="main-grid">
            {/* Recording Section */}
            <div className="card recording-card">
              <div className="card-header">
                <Volume2 size={20} />
                <h3>Аудио манба</h3>
              </div>
              
              <div className="card-content">
                {/* Record Button */}
                <button
                  onClick={isRecording ? stopRecording : startRecording}
                  className={`record-button ${isRecording ? 'recording' : ''}`}
                >
                  <div className="record-button-inner">
                    {isRecording ? (
                      <>
                        <MicOff size={32} />
                        <span>Тўхтатиш</span>
                      </>
                    ) : (
                      <>
                        <Mic size={32} />
                        <span>Ёзишни бошлаш</span>
                      </>
                    )}
                  </div>
                  {isRecording && <div className="record-pulse"></div>}
                </button>

                <div className="divider">
                  <span>ёки</span>
                </div>

                {/* Upload Button */}
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="audio/*"
                  onChange={handleFileUpload}
                  style={{display: 'none'}}
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="upload-button"
                >
                  <Upload size={24} />
                  <span>Файл юклаш</span>
                </button>

                {/* Audio Info */}
                {audioFile && (
                  <div className="audio-info">
                    <FileAudio size={20} />
                    <div className="audio-details">
                      <p className="audio-name">{audioFile.name}</p>
                      <p className="audio-size">{(audioFile.size / 1024 / 1024).toFixed(2)} МБ</p>
                    </div>
                  </div>
                )}

                {/* Audio Player */}
                {audioUrl && (
                  <audio 
                    ref={audioRef}
                    src={audioUrl} 
                    controls
                    className="audio-player"
                  />
                )}

                {/* Transcribe Button */}
                <button
                  onClick={transcribeAudio}
                  disabled={!audioFile || isLoading}
                  className={`transcribe-button ${!audioFile || isLoading ? 'disabled' : ''}`}
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="spinner" size={20} />
                      <span>Ишлов берилмоқда... {progress > 0 && `${progress}%`}</span>
                    </>
                  ) : (
                    <>
                      <Activity size={20} />
                      <span>Транскрипция қилиш</span>
                    </>
                  )}
                </button>

                {/* Progress Bar */}
                {isLoading && progress > 0 && (
                  <div className="progress-bar">
                    <div className="progress-fill" style={{width: `${progress}%`}}></div>
                  </div>
                )}

                {/* Error Message */}
                {error && (
                  <div className="error-message">
                    <span>{error}</span>
                  </div>
                )}
              </div>
            </div>

            {/* Result Section */}
            <div className="card result-card">
              <div className="card-header">
                <div className="card-title">
                  <FileAudio size={20} />
                  <h3>Натижа</h3>
                </div>
                {transcription && (
                  <div className="result-actions">
                    <button onClick={copyToClipboard} className="icon-btn copy-btn" title="Нусха олиш">
                      <Copy size={18} />
                    </button>
                    <button onClick={downloadTranscription} className="icon-btn" title="Юклаб олиш">
                      <Download size={18} />
                    </button>
                  </div>
                )}
              </div>

              <div className="card-content">
                {transcription ? (
                  <>
                    <div className="result-text">
                      <p>{transcription}</p>
                    </div>

                    {segments.length > 0 && (
                      <div className="segments">
                        <h4 className="segments-title">Вақт белгилари</h4>
                        <div className="segments-list">
                          {segments.slice(0, 5).map((segment, idx) => (
                            <div 
                              key={idx}
                              className="segment"
                              onClick={() => {
                                if (audioRef.current) {
                                  audioRef.current.currentTime = segment.start;
                                  audioRef.current.play();
                                }
                              }}
                            >
                              <p className="segment-text">{segment.text}</p>
                              <span className="segment-time">
                                {formatTime(segment.start)}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="empty-state">
                    <FileAudio size={48} />
                    <p>Транскрипция натижаси бу ерда кўринади</p>
                    <span>Аудио ёзинг ёки файл юкланг</span>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Info Footer */}
          <div className="info-footer">
            <div className="info-item">
              <span className="info-label">Форматлар:</span>
              <span>MP3, WAV, OGG, M4A</span>
            </div>
            <div className="info-item">
              <span className="info-label">Максимал ҳажм:</span>
              <span>50 МБ</span>
            </div>
            <div className="info-item">
              <span className="info-label">Модель:</span>
              <span>firdavs_ai_transcript_model</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TranscriptionApp;