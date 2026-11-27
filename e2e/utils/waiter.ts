import {type Bot} from "mineflayer";

const DEFAULT_TIMEOUT = 30_000

export async function waitToConnect(bot: Bot): Promise<void> {
  await new Promise<void>((resolve, reject) => {
    const timeout = setTimeout(() => {
      cleanup();
      reject(new Error("Bot spawn timeout"));
    }, DEFAULT_TIMEOUT);

    const cleanup = () => {
      clearTimeout(timeout);
      bot.removeListener("spawn", onSpawn);
      bot.removeListener("error", onError);
      bot.removeListener("kicked", onKicked);
      bot.removeListener("end", onEnd);
    };

    const onSpawn = () => {
      cleanup();
      resolve();
    };

    const onError = (error: Error) => {
      cleanup();
      reject(error);
    };

    const onKicked = (reason: string) => {
      cleanup();
      reject(new Error(`Bot kicked: ${reason}`));
    };

    const onEnd = () => {
      cleanup();
      reject(new Error("Bot disconnected before spawning"));
    };

    bot.once("spawn", onSpawn);
    bot.once("error", onError);
    bot.once("kicked", onKicked);
    bot.once("end", onEnd);
  });
}

export async function waitMs(ms: number) {
  await new Promise((resolve) => setTimeout(resolve, ms));
}

export async function wait(fn: () => Promise<unknown>) {
  await Promise.race([
    fn(),
    new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), DEFAULT_TIMEOUT))
  ])
}