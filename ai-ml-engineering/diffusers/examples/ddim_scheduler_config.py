#!/usr/bin/env python3
def main():
    from diffusers import DDIMScheduler
    sch = DDIMScheduler()
    print("config_keys_sample=", list(sch.config.keys())[:8])
    print("num_train_timesteps=", sch.config.num_train_timesteps)
    print("PASS")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
