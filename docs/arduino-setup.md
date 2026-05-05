# Arduino Setup

1. Open the sketch at `BatteryMatrixDisplay.ino/BatteryMatrixDisplay.ino.ino`
   in the Arduino IDE.
2. Select the intended Arduino board with the built-in LED matrix used by this
   sketch.
3. Confirm the required board package and `Arduino_LED_Matrix` support are
   installed.
4. Flash the sketch to the board.
5. Connect the board over USB and identify its serial port.

Once flashed, the display should scroll `Check sender...` until the Python host
app sends the first valid serial update.
