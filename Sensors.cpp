#include <Arduino.h>

// Motor pins
const int AIN1 = 25;
const int AIN2 = 26;
const int BIN1 = 27;
const int BIN2 = 14;

// IR sensors pins
const int LEFT_IR = 32;
const int RIGHT_IR = 33;

// Ultrasonic sensor pins
const int TRIG_PIN = 5;
const int ECHO_PIN = 18;

void stopMotors(){
    digitalWrite(AIN1, LOW);
    digitalWrite(AIN2, LOW);

    digitalWrite(BIN1, LOW);
    digitalWrite(BIN2, LOW);
}

void moveForward(){
    digitalWrite(AIN1, HIGH);
    digitalWrite(AIN2, LOW);

    digitalWrite(BIN1, HIGH);
    digitalWrite(BIN2, LOW);
}

void moveReverse(){
    digitalWrite(AIN1, LOW);
    digitalWrite(AIN2, HIGH);

    digitalWrite(BIN1, LOW);
    digitalWrite(BIN2, HIGH);
}

float getDistance(){
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);

    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);

    long duration = pulseIn(ECHO_PIN, HIGH);
    float distance = duration * 0.0343 / 2.0;
    return distance;
}

void setup()
{
    pinMode(AIN1, OUTPUT);
    pinMode(AIN2, OUTPUT);
    pinMode(BIN1, OUTPUT);
    pinMode(BIN2, OUTPUT);

    pinMode(LEFT_IR, INPUT);
    pinMode(RIGHT_IR, INPUT);

    pinMode(TRIG_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);

    Serial.begin(115200);
}

void loop()
{
    int leftSensor = digitalRead(LEFT_IR);
    int rightSensor = digitalRead(RIGHT_IR);

    float distance = getDistance();

    Serial.print("Distance: ");
    Serial.print(distance);
    Serial.println(" cm");

    if(leftSensor == LOW || rightSensor == LOW || distance <= 12.0){
        stopMotors();
        Serial.println("OBSTACLE DETECTED NOW STOPPING");
        delay(500);
        moveReverse();
        delay(500);
        stopMotors();
    }
    else{
        moveForward();
        Serial.println("MOVING");
    }

    delay(50);
}
