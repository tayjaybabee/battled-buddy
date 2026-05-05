/*
 * Author: Taylor B. | Inspyre-Softworks
 * Project: UNO Q Laptop Battery Matrix
 * File: BatteryMatrixDisplay.ino
 *
 * Description:
 *   Displays laptop battery percentage on the Arduino UNO Q LED matrix.
 *
 *   Behavior:
 *     - On startup, scrolls:
 *
 *         Check sender...
 *
 *       until the first valid Python update is received.
 *
 *     - Displays a left-to-right filled battery bar.
 *
 *     - Draws the numeric battery percentage over the bar without a percent sign.
 *
 *     - The number is inverted against the bar:
 *         - Number pixels over filled bar become blank.
 *         - Number pixels over empty space become lit.
 *
 *     - When charging, the bar repeatedly fills from the current battery level
 *       to full, then loops.
 *
 *     - Battery percentage changes do not restart the current charging animation.
 *       The new percentage is used when the next charging animation loop begins.
 *
 *     - When not charging and below 30%, the whole display blinks.
 *
 *     - If no valid Python update is received for 90 seconds, scrolls:
 *
 *         Check sender...
 *
 * Serial Input:
 *   Send:
 *
 *     percentage,charging
 *
 *   Example:
 *
 *     73,1
 *
 *   Where:
 *
 *     73:
 *       Battery percentage.
 *
 *     1:
 *       Charging / plugged in.
 *
 *     0:
 *       Not charging.
 */

#include <Arduino_LED_Matrix.h>
#include <string.h>

class BatteryMatrixDisplay {
  private:
    static constexpr uint8_t WIDTH = 13;
    static constexpr uint8_t HEIGHT = 8;
    static constexpr uint8_t FRAME_SIZE = WIDTH * HEIGHT;

    static constexpr uint8_t LOW_BATTERY_THRESHOLD = 30;

    static constexpr unsigned long BLINK_INTERVAL_MS = 500;
    static constexpr unsigned long CHARGING_ANIMATION_INTERVAL_MS = 550;
    static constexpr unsigned long SENDER_TIMEOUT_MS = 90000;
    static constexpr unsigned long SCROLL_INTERVAL_MS = 90;

    static constexpr uint8_t GLYPH_WIDTH = 3;
    static constexpr uint8_t GLYPH_HEIGHT = 5;
    static constexpr uint8_t GLYPH_SPACING = 1;

    Arduino_LED_Matrix matrix;
    uint8_t frame[FRAME_SIZE] = {0};

    uint8_t percentage = 0;
    bool charging = false;

    bool blinkVisible = true;
    unsigned long lastBlinkToggle = 0;

    uint8_t animatedFilledColumns = 0;
    uint8_t animationBaseColumns = 0;
    unsigned long lastChargingFrame = 0;

    unsigned long lastSenderUpdate = 0;
    bool hasReceivedFirstUpdate = false;

    bool timeoutModeActive = false;
    uint16_t scrollOffset = 0;
    unsigned long lastScrollFrame = 0;

    const uint8_t digits[10][GLYPH_HEIGHT] = {
      {0b111, 0b101, 0b101, 0b101, 0b111}, // 0
      {0b010, 0b110, 0b010, 0b010, 0b111}, // 1
      {0b111, 0b001, 0b111, 0b100, 0b111}, // 2
      {0b111, 0b001, 0b111, 0b001, 0b111}, // 3
      {0b101, 0b101, 0b111, 0b001, 0b001}, // 4
      {0b111, 0b100, 0b111, 0b001, 0b111}, // 5
      {0b111, 0b100, 0b111, 0b101, 0b111}, // 6
      {0b111, 0b001, 0b010, 0b100, 0b100}, // 7
      {0b111, 0b101, 0b111, 0b101, 0b111}, // 8
      {0b111, 0b101, 0b111, 0b001, 0b111}  // 9
    };

    const char* timeoutMessage() const {
      return "Check sender...";
    }

    uint8_t indexFor(uint8_t x, uint8_t y) const {
      return y * WIDTH + x;
    }

    void setPixel(uint8_t x, uint8_t y, bool enabled) {
      if (x >= WIDTH || y >= HEIGHT) {
        return;
      }

      frame[indexFor(x, y)] = enabled ? 1 : 0;
    }

    bool getPixel(uint8_t x, uint8_t y) const {
      if (x >= WIDTH || y >= HEIGHT) {
        return false;
      }

      return frame[indexFor(x, y)] > 0;
    }

    void invertPixel(uint8_t x, uint8_t y) {
      if (x >= WIDTH || y >= HEIGHT) {
        return;
      }

      setPixel(x, y, !getPixel(x, y));
    }

    void clearFrame() {
      for (uint8_t i = 0; i < FRAME_SIZE; i++) {
        frame[i] = 0;
      }
    }

    void drawBlankFrame() {
      clearFrame();
      matrix.draw(frame);
    }

    uint8_t columnsForPercentage(uint8_t value) const {
      if (value == 0) {
        return 0;
      }

      if (value >= 100) {
        return WIDTH;
      }

      return (value * WIDTH + 99) / 100;
    }

    void drawBatteryBar(uint8_t filledColumns) {
      filledColumns = constrain(filledColumns, 0, WIDTH);

      for (uint8_t y = 0; y < HEIGHT; y++) {
        for (uint8_t x = 0; x < WIDTH; x++) {
          setPixel(x, y, x < filledColumns);
        }
      }
    }

    uint8_t countDigits(uint8_t value) const {
      if (value >= 100) {
        return 3;
      }

      if (value >= 10) {
        return 2;
      }

      return 1;
    }

    void drawDigit(uint8_t digit, uint8_t startX, uint8_t startY) {
      if (digit > 9) {
        return;
      }

      for (uint8_t y = 0; y < GLYPH_HEIGHT; y++) {
        for (uint8_t x = 0; x < GLYPH_WIDTH; x++) {
          const bool strokeEnabled = digits[digit][y] & (0b100 >> x);

          if (strokeEnabled) {
            invertPixel(startX + x, startY + y);
          }
        }
      }
    }

    void drawNumber() {
      const uint8_t digitCount = countDigits(percentage);
      const uint8_t totalWidth = (digitCount * GLYPH_WIDTH) + (digitCount - 1);
      const uint8_t startX = (WIDTH - totalWidth) / 2;
      const uint8_t startY = 1;

      uint8_t numberDigits[3] = {0, 0, 0};

      if (digitCount == 3) {
        numberDigits[0] = percentage / 100;
        numberDigits[1] = (percentage / 10) % 10;
        numberDigits[2] = percentage % 10;
      } else if (digitCount == 2) {
        numberDigits[0] = percentage / 10;
        numberDigits[1] = percentage % 10;
      } else {
        numberDigits[0] = percentage;
      }

      for (uint8_t i = 0; i < digitCount; i++) {
        drawDigit(numberDigits[i], startX + (i * 4), startY);
      }
    }

    const uint8_t* glyphForChar(char character) const {
      static const uint8_t BLANK[GLYPH_HEIGHT] = {
        0b000,
        0b000,
        0b000,
        0b000,
        0b000,
      };

      static const uint8_t DOT[GLYPH_HEIGHT] = {
        0b000,
        0b000,
        0b000,
        0b000,
        0b010,
      };

      static const uint8_t C[GLYPH_HEIGHT] = {
        0b111,
        0b100,
        0b100,
        0b100,
        0b111,
      };

      static const uint8_t H[GLYPH_HEIGHT] = {
        0b101,
        0b101,
        0b111,
        0b101,
        0b101,
      };

      static const uint8_t E[GLYPH_HEIGHT] = {
        0b111,
        0b100,
        0b111,
        0b100,
        0b111,
      };

      static const uint8_t K[GLYPH_HEIGHT] = {
        0b101,
        0b110,
        0b100,
        0b110,
        0b101,
      };

      static const uint8_t S[GLYPH_HEIGHT] = {
        0b111,
        0b100,
        0b111,
        0b001,
        0b111,
      };

      static const uint8_t N[GLYPH_HEIGHT] = {
        0b101,
        0b111,
        0b111,
        0b111,
        0b101,
      };

      static const uint8_t D[GLYPH_HEIGHT] = {
        0b110,
        0b101,
        0b101,
        0b101,
        0b110,
      };

      static const uint8_t R[GLYPH_HEIGHT] = {
        0b110,
        0b101,
        0b110,
        0b101,
        0b101,
      };

      if (character >= 'a' && character <= 'z') {
        character -= 32;
      }

      switch (character) {
        case 'C':
          return C;

        case 'H':
          return H;

        case 'E':
          return E;

        case 'K':
          return K;

        case 'S':
          return S;

        case 'N':
          return N;

        case 'D':
          return D;

        case 'R':
          return R;

        case '.':
          return DOT;

        case ' ':
        default:
          return BLANK;
      }
    }

    void drawGlyph(const uint8_t* glyph, int16_t startX, uint8_t startY) {
      for (uint8_t y = 0; y < GLYPH_HEIGHT; y++) {
        for (uint8_t x = 0; x < GLYPH_WIDTH; x++) {
          const bool strokeEnabled = glyph[y] & (0b100 >> x);

          if (!strokeEnabled) {
            continue;
          }

          const int16_t pixelX = startX + x;
          const int16_t pixelY = startY + y;

          if (pixelX < 0 || pixelX >= WIDTH || pixelY < 0 || pixelY >= HEIGHT) {
            continue;
          }

          setPixel(pixelX, pixelY, true);
        }
      }
    }

    uint16_t messageWidth(const char* message) const {
      return strlen(message) * (GLYPH_WIDTH + GLYPH_SPACING);
    }

    void renderTimeoutMessage() {
      clearFrame();

      const char* message = timeoutMessage();
      const uint16_t textWidth = messageWidth(message);
      const int16_t baseX = WIDTH - scrollOffset;
      const uint8_t baseY = 1;

      for (uint16_t i = 0; i < strlen(message); i++) {
        const int16_t charX = baseX + (i * (GLYPH_WIDTH + GLYPH_SPACING));
        const uint8_t* glyph = glyphForChar(message[i]);

        drawGlyph(glyph, charX, baseY);
      }

      matrix.draw(frame);

      if (scrollOffset > WIDTH + textWidth) {
        scrollOffset = 0;
      }
    }

    bool shouldBlink() const {
      return !charging && percentage < LOW_BATTERY_THRESHOLD;
    }

    bool senderTimedOut() const {
      return hasReceivedFirstUpdate && millis() - lastSenderUpdate >= SENDER_TIMEOUT_MS;
    }

    void renderWithFilledColumns(uint8_t filledColumns) {
      clearFrame();
      drawBatteryBar(filledColumns);
      drawNumber();
      matrix.draw(frame);
    }

    void updateBlink() {
      if (!shouldBlink()) {
        if (!blinkVisible) {
          blinkVisible = true;
          render();
        }

        return;
      }

      const unsigned long now = millis();

      if (now - lastBlinkToggle >= BLINK_INTERVAL_MS) {
        blinkVisible = !blinkVisible;
        lastBlinkToggle = now;

        if (blinkVisible) {
          render();
        } else {
          drawBlankFrame();
        }
      }
    }

    void updateChargingAnimation() {
      if (percentage >= 100) {
        animationBaseColumns = WIDTH;
        animatedFilledColumns = WIDTH;
        renderWithFilledColumns(WIDTH);
        return;
      }

      const unsigned long now = millis();

      if (now - lastChargingFrame < CHARGING_ANIMATION_INTERVAL_MS) {
        return;
      }

      lastChargingFrame = now;

      if (animationBaseColumns >= WIDTH) {
        animationBaseColumns = columnsForPercentage(percentage);
        animatedFilledColumns = animationBaseColumns;
      } else if (animatedFilledColumns < animationBaseColumns) {
        animatedFilledColumns = animationBaseColumns;
      } else if (animatedFilledColumns < WIDTH) {
        animatedFilledColumns++;
      } else {
        animationBaseColumns = columnsForPercentage(percentage);
        animatedFilledColumns = animationBaseColumns;
      }

      renderWithFilledColumns(animatedFilledColumns);
    }

    void updateTimeoutMessage() {
      const unsigned long now = millis();

      if (!timeoutModeActive) {
        timeoutModeActive = true;
        scrollOffset = 0;
        lastScrollFrame = now - SCROLL_INTERVAL_MS;
      }

      if (now - lastScrollFrame < SCROLL_INTERVAL_MS) {
        return;
      }

      lastScrollFrame = now;
      renderTimeoutMessage();
      scrollOffset++;
    }

  public:
    void begin() {
      matrix.begin();
      matrix.setGrayscaleBits(1);

      const unsigned long now = millis();

      lastBlinkToggle = now;
      lastChargingFrame = now;
      lastSenderUpdate = now;
      lastScrollFrame = now - SCROLL_INTERVAL_MS;

      animationBaseColumns = columnsForPercentage(percentage);
      animatedFilledColumns = animationBaseColumns;

      drawBlankFrame();
    }

    void setStatus(int value, bool isCharging) {
      const uint8_t newPercentage = constrain(value, 0, 100);
      const bool wasWaitingForFirstUpdate = !hasReceivedFirstUpdate;
      const bool wasTimedOut = timeoutModeActive;
      const bool chargingChanged = isCharging != charging;

      percentage = newPercentage;
      charging = isCharging;

      hasReceivedFirstUpdate = true;
      lastSenderUpdate = millis();

      timeoutModeActive = false;
      scrollOffset = 0;

      blinkVisible = true;
      lastBlinkToggle = millis();

      if (wasWaitingForFirstUpdate || wasTimedOut || chargingChanged) {
        lastChargingFrame = millis();
        animationBaseColumns = columnsForPercentage(percentage);
        animatedFilledColumns = animationBaseColumns;
        render();
        return;
      }

      if (!charging) {
        render();
      }
    }

    void render() {
      renderWithFilledColumns(columnsForPercentage(percentage));
    }

    void update() {
      if (!hasReceivedFirstUpdate || senderTimedOut()) {
        updateTimeoutMessage();
        return;
      }

      if (timeoutModeActive) {
        timeoutModeActive = false;
        render();
      }

      if (charging) {
        updateChargingAnimation();
      } else {
        updateBlink();
      }
    }
};

BatteryMatrixDisplay display;

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(25);

  display.begin();
}

void handleSerialLine(String line) {
  line.trim();

  if (line.length() == 0) {
    return;
  }

  const int commaIndex = line.indexOf(',');

  int percentage = 0;
  bool charging = false;

  if (commaIndex >= 0) {
    percentage = line.substring(0, commaIndex).toInt();
    charging = line.substring(commaIndex + 1).toInt() == 1;
  } else {
    percentage = line.toInt();
  }

  if (percentage >= 0 && percentage <= 100) {
    display.setStatus(percentage, charging);
  }
}

void loop() {
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    handleSerialLine(line);
  }

  display.update();
}