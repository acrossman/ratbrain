module ratbrain_neuron #(
    parameter logic signed [31:0] A = 32'sd1311,
    parameter logic signed [31:0] B = 32'sd13107,
    parameter logic signed [31:0] C = -65 <<< 16,
    parameter logic signed [31:0] D = 8 <<< 16
)(
    input  logic clk, reset,
    input  logic signed [31:0] I_in,
    output logic signed [31:0] v_out,
    output logic spike_out
);

    localparam logic signed [31:0] THRESHOLD = 30 <<< 16;
    localparam logic signed [31:0] LUT_VMIN = -96 <<< 16;
    localparam logic signed [31:0] V_START = -65 <<< 16;

    logic signed [31:0] lut [0:63];
    initial $readmemh("lut_2mv.mem", lut);

    logic signed [31:0] v, u;
    logic fired;
    logic signed [31:0] v_reset, u_reset, v_half, v_next, u_next;
    logic signed [31:0] offset_reset, offset_half;
    logic [5:0] index_reset, index_half;
    logic signed [63:0] bv_product, recovery_product, start_product;
    logic signed [31:0] bv;

    assign fired = (v >= THRESHOLD);
    assign v_reset = fired ? C : v;
    assign u_reset = fired ? u + D : u;

    assign offset_reset = v_reset - LUT_VMIN;
    assign index_reset = (offset_reset < 0) ? 6'd0 : (offset_reset >= (128 <<< 16)) ? 6'd63 : offset_reset[22:17];
    assign v_half = v_reset + ((lut[index_reset] - u_reset + I_in) >>> 1);

    assign offset_half = v_half - LUT_VMIN;
    assign index_half = (offset_half < 0) ? 6'd0 : (offset_half >= (128 <<< 16)) ? 6'd63 : offset_half[22:17];
    assign v_next = v_half + ((lut[index_half] - u_reset + I_in) >>> 1);

    assign bv_product = B * v_next;
    assign bv = bv_product[47:16];
    assign recovery_product = A * (bv - u_reset);
    assign u_next = u_reset + recovery_product[47:16];

    assign start_product = B * V_START;

    always_ff @(posedge clk or negedge reset) begin
        if (!reset) begin
            v <= V_START;
            u <= start_product[47:16];
            spike_out <= 1'b0;
        end else begin
            v <= v_next;
            u <= u_next;
            spike_out <= fired;
        end
    end

    assign v_out = v;

endmodule
