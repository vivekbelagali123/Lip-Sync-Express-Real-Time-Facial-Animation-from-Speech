"""
Anam AI Avatar - Voice-to-Avatar with Gender Detection
Uses your custom Persona from Anam Lab

Run: python app.py
Then open: http://localhost:3001
"""

from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS
import requests
import os
import speech_recognition as sr
from pydub import AudioSegment
import io
import tempfile

app = Flask(__name__)
CORS(app)

# API KEY
ANAM_API_KEY = "YjI0Y2U2NzAtZTExNi00MWViLTg4MmQtYjJmZTAwNGQ3M2IxOjRXRkRvd2FJSUJrcU5jM2VPYU50ZlZIVUROdW5BMTMyWUQwYVRDZ2tLZlE9"

# Your Custom Persona from Lab
# This is the ID from your iframe: https://lab.anam.ai/frame/wDCji9HYncvleOLDAlmhk
CUSTOM_PERSONA_ID = "wDCji9HYncvleOLDAlmhk"

# Note: Using Persona ID instead of individual avatar/voice IDs
# The persona has all settings configured in Anam Lab

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Avatar Voice Assistant</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #7e8ba3 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 40px 20px;
            color: #2c3e50;
        }

        .container {
            background: #ffffff;
            border-radius: 16px;
            box-shadow: 0 24px 48px rgba(0, 0, 0, 0.15);
            max-width: 1100px;
            width: 100%;
            overflow: hidden;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px;
            text-align: center;
            color: white;
        }

        h1 {
            font-size: 2.5em;
            font-weight: 700;
            margin-bottom: 8px;
            letter-spacing: -0.5px;
        }

        .subtitle {
            font-size: 1.1em;
            font-weight: 300;
            opacity: 0.95;
        }

        .content {
            padding: 40px;
        }

        .section {
            margin-bottom: 32px;
        }

        .section-title {
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #667eea;
            margin-bottom: 16px;
        }

        .upload-area {
            background: linear-gradient(135deg, #f6f8fb 0%, #e9ecf1 100%);
            padding: 40px;
            border-radius: 12px;
            text-align: center;
            border: 2px dashed #cbd5e0;
            transition: all 0.3s ease;
            cursor: pointer;
        }

        .upload-area:hover {
            border-color: #667eea;
            background: linear-gradient(135deg, #f0f2f7 0%, #e5e9f0 100%);
        }

        .upload-area input[type="file"] {
            display: none;
        }

        .upload-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 14px 32px;
            border-radius: 8px;
            cursor: pointer;
            display: inline-block;
            font-weight: 600;
            font-size: 15px;
            transition: all 0.3s ease;
            border: none;
        }

        .upload-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
        }

        .upload-info {
            margin-top: 12px;
            font-size: 13px;
            color: #718096;
        }

        .controls {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }

        button {
            padding: 14px 24px;
            font-size: 15px;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            color: white;
            font-family: 'Inter', sans-serif;
        }

        .btn-record {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }

        .btn-stop-record {
            background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        }

        .btn-process {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }

        .btn-download {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
            max-width: 100%;
        }

        button:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
        }

        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }

        .recording-indicator {
            display: none;
            color: #e53e3e;
            font-weight: 600;
            font-size: 14px;
            margin: 16px 0;
            text-align: center;
        }

        .recording-indicator.active {
            display: block;
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .transcription-box {
            background: #f7fafc;
            padding: 24px;
            border-radius: 12px;
            border-left: 4px solid #667eea;
            min-height: 100px;
        }

        .transcription-box h3 {
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: #4a5568;
            margin-bottom: 12px;
        }

        .transcription-box p {
            color: #2d3748;
            font-size: 16px;
            line-height: 1.7;
        }

        .transcription-box p.empty {
            color: #a0aec0;
            font-style: italic;
        }

        .video-container {
            background: #000000;
            border-radius: 12px;
            overflow: hidden;
            min-height: 480px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
        }

        video {
            width: 100%;
            display: block;
        }

        .status-bar {
            background: #f7fafc;
            padding: 16px 24px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 500;
            text-align: center;
            margin-top: 24px;
            border: 1px solid #e2e8f0;
        }

        .status-bar.loading {
            background: #fef3c7;
            border-color: #fbbf24;
            color: #92400e;
        }

        .status-bar.connected {
            background: #d1fae5;
            border-color: #34d399;
            color: #065f46;
        }

        .status-bar.error {
            background: #fee2e2;
            border-color: #f87171;
            color: #991b1b;
        }

        .status-bar.info {
            background: #dbeafe;
            border-color: #60a5fa;
            color: #1e40af;
        }

        .gender-badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
            margin-left: 12px;
        }

        .gender-female {
            background: #fce7f3;
            color: #be185d;
            border: 1px solid #f9a8d4;
        }

        .gender-male {
            background: #dbeafe;
            color: #1e40af;
            border: 1px solid #93c5fd;
        }

        @media (max-width: 768px) {
            .content {
                padding: 24px;
            }

            h1 {
                font-size: 1.8em;
            }

            .header {
                padding: 32px 24px;
            }

            .controls {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>AI Avatar Voice Assistant</h1>
            <p class="subtitle">Transform your voice into an intelligent avatar experience</p>
        </div>

        <div class="content">
            <div class="section">
                <div class="section-title">Upload Audio File</div>
                <div class="upload-area">
                    <label for="voice-file" class="upload-btn">Choose Audio File</label>
                    <input type="file" id="voice-file" accept="audio/*">
                    <p class="upload-info">Supported formats: MP3, WAV, M4A, OGG, WEBM</p>
                </div>
            </div>

            <div class="section">
                <div class="section-title">Or Record Live</div>
                <div class="controls">
                    <button id="record-btn" class="btn-record">Start Recording</button>
                    <button id="stop-record-btn" class="btn-stop-record" disabled>Stop Recording</button>
                    <button id="process-btn" class="btn-process" disabled>Generate Avatar</button>
                </div>
                <div class="recording-indicator" id="recording-indicator">Recording in progress...</div>
            </div>

            <div class="section">
                <button id="download-btn" class="btn-download" disabled style="width: 100%;">Download Avatar Video</button>
            </div>

            <div class="section">
                <div class="section-title">Transcription</div>
                <div class="transcription-box">
                    <p id="transcription-text" class="empty">Voice transcription will appear here after processing</p>
                </div>
            </div>

            <div class="section">
                <div class="section-title">Avatar Preview</div>
                <div class="video-container">
                    <video id="persona-video" autoplay playsinline></video>
                </div>
            </div>

            <div id="status" class="status-bar info">Ready to process your audio</div>
        </div>
    </div>

    <script type="module">
        import { createClient } from "https://esm.sh/@anam-ai/js-sdk@latest";

        const voiceFileInput = document.getElementById("voice-file");
        const recordBtn = document.getElementById("record-btn");
        const stopRecordBtn = document.getElementById("stop-record-btn");
        const processBtn = document.getElementById("process-btn");
        const downloadBtn = document.getElementById("download-btn");
        const transcriptionText = document.getElementById("transcription-text");
        const statusEl = document.getElementById("status");
        const recordingIndicator = document.getElementById("recording-indicator");
        const videoElement = document.getElementById("persona-video");
        
        let anamClient = null;
        let mediaRecorder = null;
        let audioChunks = [];
        let audioBlob = null;
        let videoRecorder = null;
        let recordedVideoChunks = [];

        function updateStatus(msg, type = "info") {
            statusEl.textContent = msg;
            statusEl.className = `status-bar ${type}`;
        }

        // Handle file upload
        voiceFileInput.addEventListener("change", async (e) => {
            const file = e.target.files[0];
            if (file) {
                audioBlob = file;
                processBtn.disabled = false;
                updateStatus(`File uploaded: ${file.name}`, "connected");
            }
        });

        // Start recording
        recordBtn.addEventListener("click", async () => {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];

                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };

                mediaRecorder.onstop = () => {
                    audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                    processBtn.disabled = false;
                    updateStatus("Recording complete. Click 'Generate Avatar' to process", "connected");
                };

                mediaRecorder.start();
                recordBtn.disabled = true;
                stopRecordBtn.disabled = false;
                recordingIndicator.classList.add("active");
                updateStatus("Recording audio...", "loading");

            } catch (error) {
                console.error(error);
                updateStatus(`Microphone access error: ${error.message}`, "error");
            }
        });

        // Stop recording
        stopRecordBtn.addEventListener("click", () => {
            if (mediaRecorder && mediaRecorder.state === "recording") {
                mediaRecorder.stop();
                mediaRecorder.stream.getTracks().forEach(track => track.stop());
                recordBtn.disabled = false;
                stopRecordBtn.disabled = true;
                recordingIndicator.classList.remove("active");
            }
        });

        // Process voice and generate avatar
        processBtn.addEventListener("click", async () => {
            try {
                if (!audioBlob) {
                    updateStatus("No audio available to process", "error");
                    return;
                }

                processBtn.disabled = true;
                updateStatus("Transcribing audio and detecting voice characteristics...", "loading");

                // Send audio to backend for processing
                const formData = new FormData();
                formData.append("audio", audioBlob);

                const response = await fetch("/api/process-voice", {
                    method: "POST",
                    body: formData
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.error || "Failed to process voice");
                }

                console.log("Transcription result:", data);

                // Display transcription and gender
                const genderBadge = data.gender === "female" 
                    ? '<span class="gender-badge gender-female">Female Voice</span>'
                    : '<span class="gender-badge gender-male">Male Voice</span>';
                
                transcriptionText.innerHTML = `"${data.text}" ${genderBadge}`;
                transcriptionText.classList.remove("empty");

                // Stop existing client if any
                if (anamClient) {
                    try {
                        await anamClient.stopStreaming();
                    } catch (e) {
                        console.log("Error stopping previous client:", e);
                    }
                }

                updateStatus("Creating avatar session...", "loading");

                // Get session token with appropriate avatar based on gender
                const sessionResponse = await fetch("/api/session-token", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ gender: data.gender })
                });

                const sessionData = await sessionResponse.json();
                if (!sessionResponse.ok) throw new Error(sessionData.error);

                console.log("Session created successfully");

                updateStatus("Establishing avatar connection...", "loading");

                // Create and start avatar with input audio disabled
                anamClient = createClient(sessionData.sessionToken, {
                    disableInputAudio: true  // Disable microphone - we only want text-to-speech
                });
                
                // Wait for connection
                await anamClient.streamToVideoElement("persona-video");
                
                console.log("Avatar stream initiated, waiting for WebRTC connection...");

                // Wait for WebRTC connection to stabilize (3 seconds should be enough)
                await new Promise(resolve => setTimeout(resolve, 3000));

                updateStatus("Avatar is speaking...", "loading");

                console.log("Avatar should be ready, sending talk command");
                console.log("Sending text to avatar:", data.text);
                
                // Make avatar speak the transcribed text
                try {
                    anamClient.talk(data.text);
                    console.log("Talk command sent successfully");
                } catch (talkError) {
                    console.error("Error sending talk command:", talkError);
                    throw new Error("Failed to send talk command: " + talkError.message);
                }

                // Start recording video after avatar starts speaking
                setTimeout(() => {
                    startVideoRecording();
                }, 1000);

                // Update status after avatar finishes (give enough time for speech)
                setTimeout(() => {
                    updateStatus("Processing complete. Upload another file or record again", "connected");
                    processBtn.disabled = false;
                    stopVideoRecording();
                }, 10000);

            } catch (error) {
                console.error("Error:", error);
                updateStatus(`Error: ${error.message}`, "error");
                processBtn.disabled = false;
            }
        });

        // Video recording functions
        function startVideoRecording() {
            try {
                recordedVideoChunks = [];
                
                // Check if video element has a valid stream
                if (!videoElement.srcObject) {
                    console.log("Video element doesn't have srcObject yet, trying captureStream");
                }
                
                // Try to capture stream from video element
                let stream;
                try {
                    stream = videoElement.captureStream();
                } catch (e) {
                    console.log("captureStream failed, trying srcObject:", e);
                    stream = videoElement.srcObject;
                }

                if (!stream || stream.getTracks().length === 0) {
                    console.error("No valid stream available for recording");
                    return;
                }

                console.log("Stream tracks:", stream.getTracks());
                
                // Try different codecs
                let mimeType = 'video/webm;codecs=vp8';
                if (MediaRecorder.isTypeSupported('video/webm;codecs=vp9')) {
                    mimeType = 'video/webm;codecs=vp9';
                } else if (MediaRecorder.isTypeSupported('video/webm')) {
                    mimeType = 'video/webm';
                }

                console.log("Using mimeType:", mimeType);
                
                videoRecorder = new MediaRecorder(stream, { mimeType });

                videoRecorder.ondataavailable = (event) => {
                    if (event.data.size > 0) {
                        recordedVideoChunks.push(event.data);
                        console.log("Video chunk recorded:", event.data.size, "bytes");
                    }
                };

                videoRecorder.onstop = () => {
                    console.log("Video recording stopped, total chunks:", recordedVideoChunks.length);
                    if (recordedVideoChunks.length > 0) {
                        const blob = new Blob(recordedVideoChunks, { type: mimeType });
                        console.log("Created video blob:", blob.size, "bytes");
                        const url = URL.createObjectURL(blob);
                        downloadBtn.onclick = () => {
                            const a = document.createElement('a');
                            a.href = url;
                            a.download = `avatar-${Date.now()}.webm`;
                            a.click();
                            updateStatus("Video downloaded successfully", "connected");
                        };
                        downloadBtn.disabled = false;
                    } else {
                        console.error("No video chunks recorded");
                    }
                };

                videoRecorder.onerror = (event) => {
                    console.error("MediaRecorder error:", event);
                };

                videoRecorder.start(100); // Capture every 100ms
                console.log("Started recording video, state:", videoRecorder.state);
            } catch (error) {
                console.error("Error starting video recording:", error);
            }
        }

        function stopVideoRecording() {
            if (videoRecorder && videoRecorder.state === 'recording') {
                videoRecorder.stop();
                console.log("Stopped recording video");
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/process-voice', methods=['POST'])
def process_voice():
    """Process uploaded voice file - transcribe and detect gender"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']
        
        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_data = audio_file.read()
            
            # Convert to WAV
            try:
                audio = AudioSegment.from_file(io.BytesIO(audio_data))
                audio.export(temp_audio.name, format='wav')
            except:
                temp_audio.write(audio_data)
            
            temp_path = temp_audio.name

        # Transcribe using speech recognition
        recognizer = sr.Recognizer()
        
        with sr.AudioFile(temp_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)

        # Simple gender detection (basic heuristic)
        with sr.AudioFile(temp_path) as source:
            audio_segment = AudioSegment.from_wav(temp_path)
            avg_dbfs = audio_segment.dBFS
            gender = "female" if avg_dbfs > -20 else "male"

        # Clean up
        os.unlink(temp_path)

        return jsonify({
            'text': text,
            'gender': gender
        })

    except sr.UnknownValueError:
        return jsonify({'error': 'Could not understand audio'}), 400
    except sr.RequestError as e:
        return jsonify({'error': f'Speech recognition error: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session-token', methods=['POST'])
def create_session():
    """Create Anam session token with gender-appropriate avatar"""
    try:
        if not ANAM_API_KEY:
            return jsonify({'error': 'API key not configured'}), 500

        # Get gender from request
        data = request.get_json() or {}
        gender = data.get('gender', 'female')
        
        print(f"Creating session for gender: {gender}")
        
        # Avatar configurations for different genders
        # NOTE: To add a male avatar:
        # 1. Go to https://lab.anam.ai
        # 2. Click "Create Persona" or browse existing personas
        # 3. Select a male avatar and male voice
        # 4. Copy the avatarId and voiceId
        # 5. Update the male config below
        
        if gender == "male":
            # Male avatar configuration
            config = {
                "name": "Alex",
                "avatarId": "6cc28442-cccd-42a8-b6e4-24b7210a09c5",  # Male avatar
                "voiceId": "aeb61fbb-acde-40f5-898a-88350aaa513b",   # Male voice
                "llmId": "CUSTOMER_CLIENT_V1",
                "systemPrompt": ""
            }
        else:
            # Female configuration (Cara)
            config = {
                "name": "Cara",
                "avatarId": "30fa96d0-26c4-4e55-94a0-517025942e18",
                "voiceId": "6bfbe25a-979d-40f3-a92b-5394170af54b",
                "llmId": "CUSTOMER_CLIENT_V1",
                "systemPrompt": ""
            }

        response = requests.post(
            "https://api.anam.ai/v1/auth/session-token",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {ANAM_API_KEY}"
            },
            json={"personaConfig": config}
        )
        
        if not response.ok:
            error_msg = response.text
            print(f"Anam API Error: {response.status_code} - {error_msg}")
            return jsonify({'error': f'Failed to create session: {error_msg}'}), response.status_code
            
        return jsonify(response.json())

    except Exception as e:
        print(f"Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = 3001
    print(f"🚀 Server starting on http://localhost:{port}")
    print(f"📝 API Key configured: ✅")
    print(f"🎭 Using Custom Persona: {CUSTOM_PERSONA_ID}")
    print(f"🎤 Voice-to-Avatar with Transcription enabled")
    app.run(host='0.0.0.0', port=port, debug=True)