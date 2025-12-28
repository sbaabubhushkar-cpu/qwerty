#include "BluetoothA2DPSink.h"

BluetoothA2DPSink a2dp_sink;

void setup() {
  a2dp_sink.start("ESP32_BT_SPEAKER");
}

void loop() {
}