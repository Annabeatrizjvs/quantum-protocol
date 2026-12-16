"""Classical benchmark for the monitor photos, computed without audio I/O."""
import numpy as np


def interference(frequency_hz, delay_ms, sample_rate=8000, cycles=5):
    """Return delay in degrees, residual/input RMS ratio and gain in dB.

    The sinusoid exists before t=0. This is an ideal single-point model.
    The observation window must contain an integer number of periods.
    """
    if not 0 < frequency_hz < sample_rate / 2 or cycles < 1 or int(cycles) != cycles:
        raise ValueError("Use positive integer cycles and 0 < f < fs/2.")
    samples = cycles * sample_rate / frequency_hz
    if not np.isclose(samples, round(samples), atol=1e-9, rtol=0):
        raise ValueError("Choose an integer number of samples per observation window.")
    t = np.arange(round(samples)) / sample_rate
    tau = delay_ms / 1000
    noise = np.sin(2*np.pi*frequency_hz*t)
    residual = noise - np.sin(2*np.pi*frequency_hz*(t-tau))
    ratio = float(np.linalg.norm(residual) / np.linalg.norm(noise))
    if ratio < 1e-12:
        ratio = 0.0
    gain = float(20*np.log10(ratio)) if ratio else -np.inf
    return 360*frequency_hz*tau, ratio, gain


if __name__ == "__main__":
    print("Frequency   Delay     Phase    RMS ratio     Gain")
    for freq, ms in [(250,.67), (250,.85), (250,2), (1000,.17), (1000,2)]:
        phase, ratio, db = interference(freq, ms)
        print(f"{freq:4} Hz    {ms:4.2f} ms   {phase:5.1f}°     {ratio:.3f}     {db:+.2f} dB")
