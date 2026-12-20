// ==================================
// NEUROVOICE - ESP32
// Simulated EMG Signal Generator
// ==================================

const int sampleRate = 200;
const int sampleDelay = 1000000 / sampleRate;

unsigned long previousTime = 0;
unsigned long startTime = 0;

float phase = 0;

void setup() {
  Serial.begin(115200);

  delay(5);

  startTime = millis();

  Serial.println("NEUROVOICE,READY");
  Serial.println("MODE,SIMULATED");
  Serial.println("FORMAT,SIM,TIME,VALUE");
}

void loop() {

  unsigned long currentTime = micros();

  if (currentTime - previousTime >= sampleDelay) {

    previousTime = currentTime;

    float elapsed = (millis() - startTime) / 1000.0;

    // Simulated muscle activity
    float envelope = (sin(elapsed * 2.0) + 1.0) / 2.0;

    // Generate EMG-like waveform
    float signal =
      2048
      + envelope * 350 * sin(phase)
      + 100 * sin(phase * 3.7)
      + random(-40, 41);

    int signalValue = constrain((int)signal, 0, 4095);

    phase += 0.35;

    if (phase > 6.28318) {
      phase = 0;
    }

    // Send data to laptop
    Serial.print("SIM,");
    Serial.print(millis());
    Serial.print(",");
    Serial.println(signalValue);
  }
}