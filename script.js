const canvas = document.getElementById("signalCanvas");
const ctx = canvas.getContext("2d");

const prediction = document.getElementById("prediction");
const confidence = document.getElementById("confidence");
const message = document.getElementById("message");
const signalStatus = document.getElementById("signalStatus");
const dataSource = document.getElementById("dataSource");

const rmsValue = document.getElementById("rmsValue");
const mavValue = document.getElementById("mavValue");
const wlValue = document.getElementById("wlValue");
const activityValue = document.getElementById("activityValue");

const startButton = document.getElementById("startButton");
const stopButton = document.getElementById("stopButton");
const speakButton = document.getElementById("speakButton");

let monitoring = false;
let signalData = [];
let dataTimer;
let predictionTimer;
let predictionInProgress = false;

let lastSpokenCommand = "";
let currentCommand = "";

const MAX_POINTS = 300;
const FEATURE_WINDOW = 40;


// RESIZE GRAPH
function resizeCanvas() {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    drawSignal();
}


// DRAW SIGNAL
function drawSignal() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;

    ctx.clearRect(0, 0, width, height);

    ctx.strokeStyle = "#17364b";
    ctx.lineWidth = 1;

    for (let y = 0; y < height; y += 40) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
    }

    if (signalData.length < 2) return;

    const min = Math.min(...signalData);
    const max = Math.max(...signalData);
    const range = Math.max(max - min, 1);

    ctx.beginPath();
    ctx.strokeStyle = "#00dcff";
    ctx.lineWidth = 2;

    signalData.forEach((value, index) => {
        const x = index * width / (MAX_POINTS - 1);

        const y = height - 10 -
            ((value - min) / range) * (height - 20);

        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    });

    ctx.stroke();
}


// CALCULATE SIGNAL FEATURES
function calculateFeatures(data) {
    if (data.length < 2) return null;

    const rms = Math.sqrt(
        data.reduce((sum, value) => sum + value * value, 0)
        / data.length
    );

    const mav = data.reduce(
        (sum, value) => sum + Math.abs(value), 0
    ) / data.length;

    let wl = 0;

    for (let i = 1; i < data.length; i++) {
        wl += Math.abs(data[i] - data[i - 1]);
    }

    rmsValue.textContent = rms.toFixed(2);
    mavValue.textContent = mav.toFixed(2);
    wlValue.textContent = wl.toFixed(2);

    activityValue.textContent =
        rms > 0 ? "Signal changing" : "No variation";

    return {
        rms: rms,
        mav: mav,
        wl: wl
    };
}


// AUTOMATIC SPEECH FUNCTION
function speakCommand(command) {

    if (!("speechSynthesis" in window)) {
        return;
    }

    if (command === lastSpokenCommand) {
        return;
    }

    speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(command);

    speech.rate = 0.9;
    speech.pitch = 1;
    speech.volume = 1;

    speechSynthesis.speak(speech);

    lastSpokenCommand = command;
}


// SEND FEATURES TO AI MODEL
async function predictCommand() {

    if (!monitoring || predictionInProgress) return;

    if (signalData.length < FEATURE_WINDOW) return;

    predictionInProgress = true;

    try {

        const recentData = signalData.slice(-FEATURE_WINDOW);

        const features = calculateFeatures(recentData);

        if (!features) return;

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(features)

        });

        if (!response.ok) {
            throw new Error("AI prediction failed");
        }

        const result = await response.json();

        if (!monitoring) return;

        if (result.error) {
            throw new Error(result.error);
        }

        const command = result.prediction;

        prediction.textContent = command;

        confidence.textContent =
            "DEMO OUTPUT - Not a real confidence score";

        message.textContent = command;

        dataSource.textContent =
            "SIMULATED DATA + DEMO AI";

        speakButton.disabled = false;

        currentCommand = command;

        // SPEAK ONLY WHEN COMMAND CHANGES
        speakCommand(command);

    } catch (error) {

        prediction.textContent = "AI ERROR";

        confidence.textContent = "Check Python server";

        message.textContent = error.message;

        speakButton.disabled = true;

    } finally {

        predictionInProgress = false;
    }
}


// RECEIVE ESP32 DATA
async function receiveData() {

    if (!monitoring) return;

    try {

        const response = await fetch("/data");

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        if (data.signal_type === "SIMULATED") {

            const value = Number(data.filtered_value);

            if (!Number.isFinite(value)) {
                throw new Error("Invalid signal value");
            }

            signalData.push(value);

            if (signalData.length > MAX_POINTS) {
                signalData.shift();
            }

            drawSignal();

            calculateFeatures(
                signalData.slice(-FEATURE_WINDOW)
            );

            signalStatus.textContent =
                "CONNECTED | SIMULATED ESP32 DATA";

            dataSource.textContent =
                "SIMULATED ESP32 DATA";

        } else {

            dataSource.textContent = "WAITING FOR DATA";
        }

    } catch (error) {

        signalStatus.textContent =
            "Connection lost. Check Python server.";

        dataSource.textContent = "NO DATA";
    }
}


// START MONITORING
startButton.addEventListener("click", () => {

    if (monitoring) return;

    monitoring = true;

    signalData = [];

    lastSpokenCommand = "";
    currentCommand = "";

    prediction.textContent = "Waiting for signal...";

    confidence.textContent = "--";

    message.textContent = "Receiving ESP32 data...";

    rmsValue.textContent = "--";
    mavValue.textContent = "--";
    wlValue.textContent = "--";

    activityValue.textContent = "Waiting";

    signalStatus.textContent = "Connecting to ESP32...";

    dataSource.textContent = "WAITING";

    speakButton.disabled = true;

    receiveData();

    dataTimer = setInterval(receiveData, 100);

    predictionTimer = setInterval(
        predictCommand,
        1000
    );
});


// STOP MONITORING
stopButton.addEventListener("click", () => {

    monitoring = false;

    clearInterval(dataTimer);
    clearInterval(predictionTimer);

    prediction.textContent = "Stopped";

    confidence.textContent = "--";

    message.textContent = "Monitoring stopped";

    signalStatus.textContent = "Monitoring stopped";

    activityValue.textContent = "Stopped";

    dataSource.textContent = "STOPPED";

    speakButton.disabled = true;

    speechSynthesis.cancel();

    lastSpokenCommand = "";
});


// MANUAL SPEECH BUTTON
speakButton.addEventListener("click", () => {

    if (!currentCommand) return;

    speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(
        currentCommand
    );

    speech.rate = 0.9;

    speechSynthesis.speak(speech);
});


// INITIAL SETUP
speakButton.disabled = true;

window.addEventListener("resize", resizeCanvas);

resizeCanvas();

signalStatus.textContent = "Ready to connect";

dataSource.textContent = "WAITING";