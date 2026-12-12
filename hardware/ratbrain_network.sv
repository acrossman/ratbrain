module ratbrain_network #(
    parameter int NEURONS = 1000,
    parameter int WORDS = 16
)(
    input  logic clk, reset,
    input  logic signed [31:0] noise_in,
    output logic [9:0] neuron,
    output logic [15:0] step,
    output logic spike_valid,
    output logic [9:0] spike_neuron,
    output logic [15:0] spike_step,
    output logic step_done
);

    localparam logic signed [31:0] THRESHOLD = 30 <<< 16;
    localparam logic signed [31:0] V_START = -65 <<< 16;

    logic signed [31:0] v_mem [0:NEURONS-1];
    logic signed [31:0] u_mem [0:NEURONS-1];
    logic signed [31:0] a_mem [0:NEURONS-1];
    logic signed [31:0] b_mem [0:NEURONS-1];
    logic signed [31:0] c_mem [0:NEURONS-1];
    logic signed [31:0] d_mem [0:NEURONS-1];
    logic [63:0] weight_mem [0:NEURONS*WORDS-1];
    logic [63:0] exc_mask [0:WORDS-1];

    initial begin
        $readmemh("build/a.mem", a_mem);
        $readmemh("build/b.mem", b_mem);
        $readmemh("build/c.mem", c_mem);
        $readmemh("build/d.mem", d_mem);
        $readmemh("build/u0.mem", u_mem);
        $readmemh("build/weights.mem", weight_mem);
        $readmemh("build/exc_mask.mem", exc_mask);
        for (int i = 0; i < NEURONS; i++) v_mem[i] = V_START;
    end

    logic [WORDS*64-1:0] spikes_now, spikes_next;
    logic [4:0] word;
    logic updating;
    logic [10:0] excitatory, inhibitory;

    logic [63:0] weight_q, mask_q, spike_word_q;
    logic signed [31:0] v_q, u_q, a_q, b_q, c_q, d_q;

    always_ff @(posedge clk) begin
        weight_q <= weight_mem[neuron * WORDS + word[3:0]];
        mask_q <= exc_mask[word[3:0]];
        spike_word_q <= spikes_now[word[3:0]*64 +: 64];
        v_q <= v_mem[neuron];
        u_q <= u_mem[neuron];
        a_q <= a_mem[neuron];
        b_q <= b_mem[neuron];
        c_q <= c_mem[neuron];
        d_q <= d_mem[neuron];
    end


    logic [63:0] hits;
    logic [6:0] excitatory_hits, inhibitory_hits;
    assign hits = weight_q & spike_word_q;

    always_comb begin
        excitatory_hits = 0;
        inhibitory_hits = 0;
        for (int k = 0; k < 64; k++) begin
            excitatory_hits = excitatory_hits + {6'd0, hits[k] & mask_q[k]};
            inhibitory_hits = inhibitory_hits + {6'd0, hits[k] & ~mask_q[k]};
        end
    end

    logic signed [31:0] synaptic, I_total, v_next, u_next;
    logic fired;
    assign synaptic = ($signed({21'd0, excitatory}) <<< 15) - ($signed({21'd0, inhibitory}) <<< 16);
    assign I_total = noise_in + synaptic;

    ratbrain_update update (
        .v(v_q), .u(u_q), .I_in(I_total),
        .a(a_q), .b(b_q), .c(c_q), .d(d_q),
        .v_next(v_next), .u_next(u_next), .fired(fired)
    );

    logic [WORDS*64-1:0] spikes_next_with_this;
    always_comb begin
        spikes_next_with_this = spikes_next;
        spikes_next_with_this[neuron] = (v_next >= THRESHOLD);
    end

    always_ff @(posedge clk) begin
        if (!reset) begin
            neuron <= 0;
            step <= 0;
            word <= 0;
            updating <= 1'b0;
            excitatory <= 0;
            inhibitory <= 0;
            spikes_now <= '0;
            spikes_next <= '0;
            spike_valid <= 1'b0;
            step_done <= 1'b0;
        end else begin
            spike_valid <= 1'b0;
            step_done <= 1'b0;
            if (!updating) begin
                if (word >= 1) begin
                    excitatory <= excitatory + {4'd0, excitatory_hits};
                    inhibitory <= inhibitory + {4'd0, inhibitory_hits};
                end
                if (word == WORDS) begin
                    updating <= 1'b1;
                end else begin
                    word <= word + 1;
                end
            end else begin
                v_mem[neuron] <= v_next;
                u_mem[neuron] <= u_next;
                spike_valid <= fired;
                spike_neuron <= neuron;
                spike_step <= step;
                excitatory <= 0;
                inhibitory <= 0;
                word <= 0;
                updating <= 1'b0;
                if (neuron == NEURONS - 1) begin
                    spikes_now <= spikes_next_with_this;
                    spikes_next <= '0;
                    neuron <= 0;
                    step <= step + 1;
                    step_done <= 1'b1;
                end else begin
                    spikes_next <= spikes_next_with_this;
                    neuron <= neuron + 1;
                end
            end
        end
    end

endmodule
