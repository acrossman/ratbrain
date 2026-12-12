`timescale 1ns/1ps

module ratbrain_network_tb #(
    parameter int STEPS = 1000
);
    localparam int NEURONS = 1000;
    localparam int NOISE_STEPS = 1000;

    logic clk = 1'b0;
    logic reset;
    logic signed [31:0] noise_in;
    logic [9:0] neuron, spike_neuron;
    logic [15:0] step, spike_step;
    logic spike_valid, step_done;

    logic signed [31:0] noise_mem [0:NEURONS*NOISE_STEPS-1];
    initial $readmemh("build/noise.mem", noise_mem);

    ratbrain_network #(.NEURONS(NEURONS)) network (
        .clk, .reset, .noise_in, .neuron, .step,
        .spike_valid, .spike_neuron, .spike_step, .step_done
    );

    assign noise_in = noise_mem[step * NEURONS + neuron];

    always #5 clk = ~clk;

    int out;
    longint cycles = 0;

    always @(posedge clk) begin
        cycles <= cycles + 1;
        if (spike_valid) $fdisplay(out, "%0d,%0d", spike_step, spike_neuron);
        if (step_done && step == STEPS) begin
            $display("finished %0d steps in %0d cycles (%0d per step)", STEPS, cycles, cycles / STEPS);
            $fclose(out);
            $finish;
        end
    end

    initial begin
        out = $fopen("build/hw_spikes.csv", "w");
        $fdisplay(out, "t,neuron");
        reset = 1'b0;
        repeat (2) @(posedge clk);
        reset = 1'b1;
    end
endmodule
