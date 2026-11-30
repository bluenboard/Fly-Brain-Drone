
#include <Arduino.h>

//sensor pins
const int LEFT_IR = 19;
const int RIGHT_IR = 18;
const int ECHO_PIN = 12;
const int TRIG_PIN = 13;

//motor pins
const int AIN1 = 4;
const int AIN2 = 5;
const int BIN1 = 2;
const int BIN2 = 15;

//stop if no communication
unsigned long lastCommandTime = 0;
const unsigned long COMMAND_TIMEOUT = 5000;

//ultrasonic function
float getDistance() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duration = pulseIn(ECHO_PIN, HIGH, 30000);

  if (duration == 0) {
    return -1.0;
  }

  return duration * 0.0343 / 2.0;
}

//motor control
void stopMotors() {
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, LOW);
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, LOW);
}

void forward() {
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);

  digitalWrite(BIN1, HIGH);
  digitalWrite(BIN2, LOW);
}

void turnLeft() {
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, HIGH);

  digitalWrite(BIN1, HIGH);
  digitalWrite(BIN2, LOW);
}

void turnRight() {
  // Pivot right
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);

  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, HIGH);
}

//handles movement commands from py file
void handleCommand(char command) {
  switch (command) {
    case 'F':
      forward();
      break;

    case 'L':
      turnLeft();
      break;

    case 'R':
      turnRight();
      break;

    case 'S':
    default:
      stopMotors();
      break;
  }

  lastCommandTime = millis();
}

//initalizes hardware
void setup() {
  Serial.begin(115200);

  pinMode(LEFT_IR, INPUT);
  pinMode(RIGHT_IR, INPUT);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(BIN2, OUTPUT);

  stopMotors();

  digitalWrite(TRIG_PIN, LOW);

  lastCommandTime = millis();
}

//main loop
void loop() {
  //reads sensors
  float distance = getDistance();

  int leftIR = digitalRead(LEFT_IR);
  int rightIR = digitalRead(RIGHT_IR);

  //sends to py file
  Serial.print("S,");
  Serial.print(distance);
  Serial.print(",");
  Serial.print(leftIR);
  Serial.print(",");
  Serial.println(rightIR);

  //gets motor commands
  while (Serial.available() > 0) {
    char command = Serial.read();

    if (command == 'F' || command == 'L' ||
        command == 'R' || command == 'S') {
      handleCommand(command);
    }
  }

  //emergency stop
  if (millis() - lastCommandTime > COMMAND_TIMEOUT) {
    stopMotors();
  }

  delay(200);
}
