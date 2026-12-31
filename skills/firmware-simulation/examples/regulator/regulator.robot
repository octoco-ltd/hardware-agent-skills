*** Settings ***
Suite Setup       Renode Suite Setup
Suite Teardown    Renode Suite Teardown
Test Setup        Boot
Test Teardown     Renode Test Teardown
Resource          ${RENODEKEYWORDS}

*** Keywords ***
Boot
    Execute Command    logFile @${CURDIR}/results/renode.log true
    Execute Command    include @${CURDIR}/BuckPlant.cs
    Execute Command    mach create
    Execute Command    machine LoadPlatformDescription @platforms/cpus/stm32f4.repl
    Execute Command    machine LoadPlatformDescription @${CURDIR}/plant.repl
    Execute Command    sysbus LoadELF @${CURDIR}/firmware.elf
    # Renode's timers don't follow the clock setup. This is the speed the setup should give;
    # "The Clock Is What The Timers Assume" checks that it does.
    Execute Command    sysbus.timer2 Frequency 84000000
    # Renode counts instructions, not cycles. Two cycles for each at 168 MHz is slow on purpose:
    # with 125, a control step that takes longer than its period passed.
    Execute Command    cpu PerformanceInMips 84
    Create Terminal Tester    sysbus.usart2    timeout=2
    Create Log Tester    0.1

Register
    [Arguments]    ${address}
    ${text}=    Execute Command    sysbus ReadDoubleWord ${address}
    ${value}=    Evaluate    int("${text.strip()}", 16)
    RETURN    ${value}

Output Should Be
    [Arguments]    ${volts}
    # The circuit's own voltage, not the one that the firmware believes it has.
    ${text}=    Execute Command    sysbus.plant Vout
    Should Be True    abs(${text.strip()} - ${volts}) <= 0.05    msg=the output is ${text.strip()} V

*** Test Cases ***
Starts Without Going Too High
    # The highest value of the whole start: a look at the end misses the peak.
    Wait For Line On Uart    t:1000
    ${highest}=    Execute Command    sysbus.plant Highest
    Should Be True    ${highest.strip()} <= 4.0    msg=the output went up to ${highest.strip()} V
    Output Should Be    3.3

Holds The Output After A Load Step
    Wait For Line On Uart    t:500
    Execute Command    sysbus.plant Load 0.5
    Wait For Line On Uart    t:1500
    Output Should Be    3.3

Regulates Again After A Supply Dip
    # The controller can't reach 3.3 V from 3 V. What it adds up meanwhile must not hold it up later.
    Wait For Line On Uart    t:500
    Execute Command    sysbus.plant Vin 3
    Wait For Line On Uart    t:5500
    Execute Command    sysbus.plant Vin 12
    Wait For Line On Uart    t:6500
    Output Should Be    3.3

Finishes Every Control Step In Time
    ${line}=    Wait For Line On Uart    t:1000 mv:\\d+ late:(\\d+)    treatAsRegex=true
    Should Be Equal    ${line.Groups[0]}    0

The Outputs Are Switched On
    # Renode's timer 1 ignores the switch between the timer and its pins (MOE, bit 15 of BDTR:
    # RM0090 Rev 23, p. 581) and only logs the write. Without it the board does nothing at all.
    Wait For Log Entry    timer1: Unhandled write to offset 0x44. Unhandled bits: [15] when writing value 0x8000

The Clock Is What The Timers Assume
    # RM0090 Rev 23, section 7.3.2, p. 227 (PLL) and section 7.3.3, p. 229-231 (prescalers, SWS).
    # 8 MHz crystal. Timers on APB1 run at twice its clock when it is divided: section 7.2, p. 218.
    Wait For Line On Uart    boot
    ${pll}=    Register    0x40023804
    ${cfg}=    Register    0x40023808
    Should Be Equal As Integers    ${${cfg} >> 2 & 3}    2    msg=the PLL doesn't drive the chip
    ${n}=    Evaluate    ${pll} >> 6 & 0x1FF
    ${m}=    Evaluate    ${pll} & 0x3F
    ${p}=    Evaluate    2 * ((${pll} >> 16 & 3) + 1)
    ${divider}=    Evaluate    {0: 1, 4: 2, 5: 4, 6: 8, 7: 16}[${cfg} >> 10 & 7]
    ${timer}=    Evaluate    8000000 * ${n} // ${m} // ${p} // ${divider} * (2 if ${divider} > 1 else 1)
    Should Be Equal As Integers    ${timer}    84000000
