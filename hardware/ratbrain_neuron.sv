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

    localparam logic signed [31:0] V_START = -65 <<< 16;

    logic signed [31:0] v, u, v_next, u_next;
    logic fired;
    logic signed [63:0] start_product;

    ratbrain_update update (
        .v(v), .u(u), .I_in(I_in),
        .a(A), .b(B), .c(C), .d(D),
        .v_next(v_next), .u_next(u_next), .fired(fired)
    );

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
