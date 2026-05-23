PROGRAM plc_prg
  VAR
    StartButton AT %IX0.0 : BOOL;
    StopButton  AT %IX0.1 : BOOL;
    Motor       AT %QX0.0 : BOOL;
    Setpoint    AT %MW0   : INT;
    Speed       AT %MW1   : INT;
  END_VAR

  (* Motor seal-in latch: press Start to run, press Stop to halt *)
  Motor := (StartButton OR Motor) AND NOT StopButton;

END_PROGRAM


CONFIGURATION Config0

  RESOURCE Res0 ON PLC
    TASK task0(INTERVAL := T#20ms, PRIORITY := 0);
    PROGRAM instance0 WITH task0 : plc_prg;
  END_RESOURCE
END_CONFIGURATION
