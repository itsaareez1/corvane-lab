# Hints for Range Challenge 34

**Hint 1.** Three devices only read. Look for the function codes that
write: `modbus.func_code in {5,6,15,16,22,23}`.

**Hint 2.** A register is a number from 0 to 65,535. How would you store
minus 20 in it? And look at the display's answers: the real temperature
is -199 or so. In which unit?

**Hint 3.** Two bytes per register, one letter per byte. The two long
writes don't start at the same register. Which one belongs first?
