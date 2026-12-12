module ratbrain_update (
    input  logic signed [31:0] v, u, I_in,
    input  logic signed [31:0] a, b, c, d,
    output logic signed [31:0] v_next, u_next,
    output logic fired
);

    localparam logic signed [31:0] THRESHOLD = 30 <<< 16;
    localparam logic signed [31:0] LUT_VMIN = -96 <<< 16;

    logic signed [31:0] lut [0:63];
    initial $readmemh("lut_2mv.mem", lut);

    logic signed [31:0] v_reset, u_reset, v_half;
    logic signed [31:0] offset_reset, offset_half;
    logic [5:0] index_reset, index_half;
    logic signed [63:0] bv_product, recovery_product;
    logic signed [31:0] bv;

    assign fired = (v >= THRESHOLD);
    assign v_reset = fired ? c : v;
    assign u_reset = fired ? u + d : u;

    assign offset_reset = v_reset - LUT_VMIN;
    assign index_reset = (offset_reset < 0) ? 6'd0 : (offset_reset >= (128 <<< 16)) ? 6'd63 : offset_reset[22:17];
    assign v_half = v_reset + ((lut[index_reset] - u_reset + I_in) >>> 1);

    assign offset_half = v_half - LUT_VMIN;
    assign index_half = (offset_half < 0) ? 6'd0 : (offset_half >= (128 <<< 16)) ? 6'd63 : offset_half[22:17];
    assign v_next = v_half + ((lut[index_half] - u_reset + I_in) >>> 1);

    assign bv_product = b * v_next;
    assign bv = bv_product[47:16];
    assign recovery_product = a * (bv - u_reset);
    assign u_next = u_reset + recovery_product[47:16];

endmodule
