char receivedChar;
String inputString = "";

// Primary 6 7
// soln 8 9
//secondary 4 5
//pillar 12 13


const int pwmValue = 100;
const int pwmValue2 = 70;
const int pwmValuef = 150;

// Motor 1 pins
const int M1_IN1 = 6;
const int M1_IN2 = 7;

// Motor 2 pins
const int M2_IN1 = 4;
const int M2_IN2 = 5;

// Motor 3 pins
const int M3_IN1 = 12;
const int M3_IN2 = 13;

const int IN1 = 8; // BTS7960 IN1
const int IN2 = 9; // BTS7960 IN2

void setup() {
  Serial.begin(9600);
  Serial.println("Ready to receive commands...");

  pinMode(M1_IN1, OUTPUT); pinMode(M1_IN2, OUTPUT);
  pinMode(M2_IN1, OUTPUT); pinMode(M2_IN2, OUTPUT);
  pinMode(M3_IN1, OUTPUT); pinMode(M3_IN2, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);

  stopAllMotors();
}

void loop() {
  // Serial input
  if (Serial.available() > 0) {
    receivedChar = Serial.read();
    inputString += receivedChar;

    if (inputString.length() == 2 || inputString == "S") {
      Serial.print("Received: ");
      Serial.println(inputString);
      handleCommand(inputString);
      inputString = "";
    }
  }
}

void handleCommand(String cmd) {
  cmd.trim();
  stopAllMotors();  // Always stop all motors first

  if (cmd == "S") {
    return;
  }

  else if (cmd == "LU") {
    runMotorBackward(M1_IN1, M1_IN2);
    runMotorForward(M2_IN1, M2_IN2);
    runMotorForward(M3_IN1, M3_IN2);
  }

  else if (cmd == "RU") {
    runMotorForward(M1_IN1, M1_IN2);
    runMotorForward(M2_IN1, M2_IN2);
    runMotorForward(M3_IN1, M3_IN2);
  }
  else if (cmd == "CX") {
    //stopMotor(M1_IN1, M1_IN2);
    runMotorForward(M2_IN1, M2_IN2);
    runMotorBackward(M3_IN1, M3_IN2);
  }
  else if (cmd == "LD") {
    runMotorBackward(M1_IN1, M1_IN2);
    runMotorBackward(M2_IN1, M2_IN2);
    runMotorBackward(M3_IN1, M3_IN2);
  }
  else if (cmd == "RD") {
    runMotorForward(M1_IN1, M1_IN2);
    runMotorBackward(M2_IN1, M2_IN2);
    runMotorBackward(M3_IN1, M3_IN2);
  }

  else if (cmd == "VU") {
    stopMotor(M1_IN1, M1_IN2);
    runMotorForward(M2_IN1, M2_IN2);
    runMotorForward(M3_IN1, M3_IN2);
  }

  else if (cmd == "VD") {
    stopMotor(M1_IN1, M1_IN2);
    runMotorBackward(M2_IN1, M2_IN2);
    runMotorBackward(M3_IN1, M3_IN2);
  }

  else if (cmd == "RH") {
    runMotorForward(M1_IN1, M1_IN2);
  }

  else if (cmd == "LH") {
    runMotorBackward(M1_IN1, M1_IN2);
  }
  else if(cmd == "WT"){
    // digitalWrite(10, HIGH); // Set pin 10 to HIGH
    // digitalWrite(11, LOW);  // Set pin 11 to LOW
    // delay(1000);
    // digitalWrite(10, LOW); // Set pin 10 to HIGH
    // digitalWrite(11, LOW);  // Set pin 11 to LOW
    // delay(1000);
    stopMotor(M1_IN1, M1_IN2);
    runMotorForwardf(M3_IN1, M3_IN2);
    runMotorBackwardf(M2_IN1, M2_IN2);
  }
  else if (cmd == "UC") {
    stopMotor(M1_IN1, M1_IN2);
    runMotorBackward2(M2_IN1, M2_IN2);
    runMotorBackward2(M3_IN1, M3_IN2);
  }
  else if (cmd == "LC") {
    runMotorForward2(M1_IN1, M1_IN2);
  }
  else if (cmd == "RC") {
    runMotorBackward2(M1_IN1, M1_IN2);
  }
  else if (cmd == "FC") {
    //stopMotor(M1_IN1, M1_IN2);
    runMotorForward2(M2_IN1, M2_IN2);
    runMotorBackward2(M3_IN1, M3_IN2);
  }
  
  else if(cmd == "TX"){
    digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  delay(400); // 1 second ON

  // Stop
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  delay(400); // 1 second OFF
    // digitalWrite(10, LOW); // Set pin 10 to HIGH
    // digitalWrite(11, LOW);  // Set pin 11 to LOW
    // delay(1000);
  }

  else {
    stopAllMotors(); // fallback safety
  }
}

// Motor control functions
void runMotorForward(int pin1, int pin2) {
  analogWrite(pin1, pwmValue);
  analogWrite(pin2, 0);
}

void runMotorBackward(int pin1, int pin2) {
  analogWrite(pin1, 0);
  analogWrite(pin2, pwmValue);
}

void runMotorForward2(int pin1, int pin2) {
  analogWrite(pin1, pwmValue2);
  analogWrite(pin2, 0);
}

void runMotorBackward2(int pin1, int pin2) {
  analogWrite(pin1, 0);
  analogWrite(pin2, pwmValue2);
}

void runMotorForwardf(int pin1, int pin2) {
  analogWrite(pin1, pwmValuef);
  analogWrite(pin2, 0);
}

void runMotorBackwardf(int pin1, int pin2) {
  analogWrite(pin1, 0);
  analogWrite(pin2, pwmValuef);
}

void stopMotor(int pin1, int pin2) {
  analogWrite(pin1, 0);
  analogWrite(pin2, 0);
}

void stopAllMotors() {
  stopMotor(M1_IN1, M1_IN2);
  stopMotor(M2_IN1, M2_IN2);
  stopMotor(M3_IN1, M3_IN2);
}
