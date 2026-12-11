module izhikevich_exact_neuron #(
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
    localparam logic signed [31:0] QUADRATIC = 32'sd2621;
    localparam logic signed [31:0] LINEAR = 5 <<< 16;
    localparam logic signed [31:0] CONSTANT = 140 <<< 16;
    localparam logic signed [31:0] V_START = -65 <<< 16;


    logic signed [31:0] v, u;
    logic fired;
    logic signed [31:0] v_reset, u_reset, v_half, v_next, u_next;
    logic signed [63:0] square_reset, square_half, quad_reset, quad_half, lin_reset, lin_half;
    logic signed [31:0] curve_reset, curve_half;
    logic signed [63:0] bv_product, recovery_product, start_product;
    logic signed [31:0] bv;

    assign fired = (v >= THRESHOLD);
    assign v_reset = fired ? C : v;
    assign u_reset = fired ? u + D : u;

    assign square_reset = v_reset * v_reset;
    assign quad_reset = QUADRATIC * square_reset[47:16];
    assign lin_reset = LINEAR * v_reset;
    assign curve_reset = quad_reset[47:16] + lin_reset[47:16] + CONSTANT;
    assign v_half = v_reset + ((curve_reset - u_reset + I_in) >>> 1);

    assign square_half = v_half * v_half;
    assign quad_half = QUADRATIC * square_half[47:16];
    assign lin_half = LINEAR * v_half;
    assign curve_half = quad_half[47:16] + lin_half[47:16] + CONSTANT;
    assign v_next = v_half + ((curve_half - u_reset + I_in) >>> 1);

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
