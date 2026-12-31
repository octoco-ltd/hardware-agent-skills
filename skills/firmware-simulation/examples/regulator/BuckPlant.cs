// The circuit on the other side of the pins: an averaged buck stage and the ADC that measures it.
// It takes the place of ADC1, reads the duty from TIM1 and moves on by 5 us of simulated time.
using System;
using Antmicro.Renode.Core;
using Antmicro.Renode.Logging;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.Timers;
using Antmicro.Renode.Time;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    public class BuckPlant : IDoubleWordPeripheral, IKnownSize
    {
        public BuckPlant(IMachine machine)
        {
            this.machine = machine; Load = 1.0; Vin = 12.0; OffsetCounts = 0;
            var t = new LimitTimer(machine.ClockSource, 1000000, this, "plant", limit: 5, direction: Direction.Ascending, enabled: true, eventEnabled: true, autoUpdate: true);
            t.LimitReached += Step;
        }
        void Step()
        {
            var bus = machine.GetSystemBus(this);
            double ccr = bus.ReadDoubleWord(0x40010034), arr = bus.ReadDoubleWord(0x4001002C);
            Duty = arr > 0 ? Math.Min(1.0, ccr / (arr + 1)) : 0;
            const double L = 100e-6, C = 470e-6, Rs = 0.05; const int n = 10; double dt = 5e-6 / n;
            for(int i = 0; i < n; i++) { il += dt * (Duty * Vin - il * Rs - vc) / L; vc += dt * (il - vc / Load) / C; }
            highest = Math.Max(highest, vc); lowest = Math.Min(lowest, vc);
        }
        uint Sample() => (uint)Math.Max(0, Math.Min(4095, vc / 2 / 3.3 * 4095 + OffsetCounts));
        public uint ReadDoubleWord(long offset)  // ADC1 of an STM32F4: SR.EOC always set, DR = sample now
        {
            if(offset == 0x0) return 2;
            if(offset == 0x4C) return Sample();
            this.Log(LogLevel.Noisy, "ADC read of 0x{0:X} not modelled", offset); return 0;
        }
        public void WriteDoubleWord(long offset, uint value) { }
        public void Reset() { il = 0; vc = 0; }
        public string Vout => vc.ToString("F3");
        public void Watch() { highest = lowest = vc; }  // Highest and Lowest count from here
        public string Highest => highest.ToString("F3");
        public string Lowest => lowest.ToString("F3");
        public double Duty { get; set; }
        public double Load { get; set; }
        public double Vin { get; set; }
        public double OffsetCounts { get; set; }
        public long Size => 0x100;
        double il, vc, highest, lowest; readonly IMachine machine;
    }
}
