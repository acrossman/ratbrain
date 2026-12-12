set part xc7s50csga324-1
set period 10.0
cd [file dirname [file normalize [info script]]]
file mkdir reports

read_verilog -sv {ratbrain_update.sv ratbrain_network.sv}
read_mem {lut_2mv.mem a.mem b.mem c.mem d.mem u0.mem weights.mem exc_mask.mem}
read_xdc constraints.xdc

synth_design -top ratbrain_network -part $part -mode out_of_context
report_utilization -file reports/utilization_after_synthesis.txt

opt_design
place_design
route_design

report_utilization -file reports/utilization.txt
report_utilization -hierarchical -file reports/utilization_by_module.txt
report_timing_summary -max_paths 10 -file reports/timing.txt

set slack [get_property SLACK [get_timing_paths -max_paths 1 -setup]]
set fmax [expr {1000.0 / ($period - $slack)}]
set summary "worst slack $slack ns at a $period ns clock, so the fastest clock is about [format %.1f $fmax] MHz"
puts $summary
set out [open reports/summary.txt w]
puts $out $summary
close $out
