declare const _default: {
    content: string[];
    theme: {
        extend: {
            colors: {
                base: string;
                panel: string;
                accent: string;
            };
            boxShadow: {
                glow: string;
            };
            backdropBlur: {
                cyber: string;
            };
            fontFamily: {
                sans: [string, string, string];
                orbitron: [string, string];
            };
            keyframes: {
                pulseGlow: {
                    "0%, 100%": {
                        boxShadow: string;
                    };
                    "50%": {
                        boxShadow: string;
                    };
                };
            };
            animation: {
                pulseGlow: string;
            };
        };
    };
    plugins: never[];
};
export default _default;
