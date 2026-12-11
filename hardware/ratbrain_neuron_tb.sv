`timescale 1ns/1ps

module ratbrain_neuron_tb;
    localparam int STEPS = 250;
    localparam int PATTERNS = 7;

    logic clk = 1'b0;
    logic reset;
    logic signed [31:0] I_in;
    logic signed [31:0] v_out [PATTERNS];
    logic spike_out [PATTERNS];
    string names [PATTERNS] = '{"RS", "IB", "CH", "FS", "LTS", "TC", "RZ"};

    ratbrain_neuron #(.A(32'sd1311), .B(32'sd13107), .C(-65 <<< 16), .D(8 <<< 16)) rs  (.clk, .reset, .I_in, .v_out(v_out[0]), .spike_out(spike_out[0]));
    ratbrain_neuron #(.A(32'sd1311), .B(32'sd13107), .C(-55 <<< 16), .D(4 <<< 16)) ib  (.clk, .reset, .I_in, .v_out(v_out[1]), .spike_out(spike_out[1]));
    ratbrain_neuron #(.A(32'sd1311), .B(32'sd13107), .C(-50 <<< 16), .D(2 <<< 16)) ch  (.clk, .reset, .I_in, .v_out(v_out[2]), .spike_out(spike_out[2]));
    ratbrain_neuron #(.A(32'sd6554), .B(32'sd13107), .C(-65 <<< 16), .D(2 <<< 16)) fs  (.clk, .reset, .I_in, .v_out(v_out[3]), .spike_out(spike_out[3]));
    ratbrain_neuron #(.A(32'sd1311), .B(32'sd16384), .C(-65 <<< 16), .D(2 <<< 16)) lts (.clk, .reset, .I_in, .v_out(v_out[4]), .spike_out(spike_out[4]));
    ratbrain_neuron #(.A(32'sd1311), .B(32'sd16384), .C(-65 <<< 16), .D(32'sd3277)) tc (.clk, .reset, .I_in, .v_out(v_out[5]), .spike_out(spike_out[5]));
    ratbrain_neuron #(.A(32'sd6554), .B(32'sd17039), .C(-65 <<< 16), .D(2 <<< 16)) rz  (.clk, .reset, .I_in, .v_out(v_out[6]), .spike_out(spike_out[6]));

    always #5 clk = ~clk;

    function automatic logic signed [31:0] input_at(int t);
        if (t >= 20 && t < 220) return 10 <<< 16;
        return 0;
    endfunction

    initial begin
        reset = 1'b0;
        I_in = 0;
        #12 reset = 1'b1;
        $display("pattern,t,v");
        for (int t = 0; t < STEPS; t++) begin
            I_in = input_at(t);
            for (int k = 0; k < PATTERNS; k++) begin
                $display("%s,%0d,%.4f", names[k], t, $itor(v_out[k]) / 65536.0);
            end
            @(posedge clk);
            #1;
        end
        $finish;
    end
endmodule
