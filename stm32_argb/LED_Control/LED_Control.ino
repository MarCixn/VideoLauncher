// STM32 Blue Pill - LED Control via USB HID (WebHID compatible)
// Sterowanie dioda PC13 przez Web HID API

#include <USBComposite.h>

#define LED_PIN PC13

USBHID HID;
HIDRaw<64, 64> raw(HID);

const uint8_t reportDescriptor[] = {
    0x06, 0x00, 0xFF,  // Usage Page (Vendor Defined 0xFF00)
    0x09, 0x01,        // Usage (Vendor Usage 1)
    0xA1, 0x01,        // Collection (Application)
    0x09, 0x02,        //   Usage (Vendor Usage 2)
    0x15, 0x00,        //   Logical Minimum (0)
    0x26, 0xFF, 0x00,  //   Logical Maximum (255)
    0x75, 0x08,        //   Report Size (8)
    0x95, 0x40,        //   Report Count (64)
    0x81, 0x02,        //   Input (Data,Var,Abs)
    0x09, 0x03,        //   Usage (Vendor Usage 3)
    0x15, 0x00,        //   Logical Minimum (0)
    0x26, 0xFF, 0x00,  //   Logical Maximum (255)
    0x75, 0x08,        //   Report Size (8)
    0x95, 0x40,        //   Report Count (64)
    0x91, 0x02,        //   Output (Data,Var,Abs)
    0xC0               // End Collection
};

uint8_t ledState = 0;

void setup() {
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, HIGH); // LED OFF (active low)

    HID.begin(reportDescriptor, sizeof(reportDescriptor));
    while (!USBComposite);
}

void loop() {
    uint8_t buf[64];

    if (raw.getOutput(buf)) {
        uint8_t cmd = buf[0];

        if (cmd == 0x01) {
            // LED ON
            digitalWrite(LED_PIN, LOW);
            ledState = 1;
        } else if (cmd == 0x00) {
            // LED OFF
            digitalWrite(LED_PIN, HIGH);
            ledState = 0;
        } else if (cmd == 0x02) {
            // Toggle
            ledState = !ledState;
            digitalWrite(LED_PIN, ledState ? LOW : HIGH);
        }

        // Send response
        memset(buf, 0, 64);
        buf[0] = ledState;
        buf[1] = 0xAA; // ACK
        raw.send(buf, 64);
    }
}
