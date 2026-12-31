# Convert recording (source) seconds to original YouTube timecode by removing the ad breaks.
import sys
ADS = [(317.7, 421.9), (667.8, 674.95), (934.85, 942.25)]
def orig(t):
    return t - sum(min(b, t) - a for a, b in ADS if t > a)
def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"
if __name__ == "__main__":
    for x in sys.argv[1:]: print(x, mmss(orig(float(x))))
