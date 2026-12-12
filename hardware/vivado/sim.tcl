set part xc7s50csga324-1
set steps 100
cd [file dirname [file normalize [info script]]]

create_project -force -part $part sim_proj sim_proj
add_files {ratbrain_update.sv ratbrain_network.sv lut_2mv.mem a.mem b.mem c.mem d.mem u0.mem weights.mem exc_mask.mem}
add_files -fileset sim_1 {ratbrain_network_tb.sv noise.mem}
set_property top ratbrain_network_tb [get_filesets sim_1]
set_property generic "STEPS=$steps" [get_filesets sim_1]
set_property -name xsim.simulate.runtime -value all -objects [get_filesets sim_1]

launch_simulation
close_sim
file copy -force sim_proj/sim_proj.sim/sim_1/behav/xsim/hw_spikes.csv hw_spikes.csv
puts "wrote hw_spikes.csv for $steps ms"
