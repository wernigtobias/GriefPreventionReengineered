import {afterAll, beforeAll, describe, expect, test,} from "vitest";
import {MinecraftContainer} from "../containers/minecraft";
import {waitMs} from "../utils/waiter";
import {BotFactory} from "../utils/bot.ts";

describe("Minecraft Server Smoke Test", () => {
    let minecraft: MinecraftContainer;
    let botFactory: BotFactory;

    beforeAll(async () => {
        // try {
        minecraft = new MinecraftContainer();
        process.stdout.write("Container starts\n");
        await minecraft.start();
        process.stdout.write("\n\n===============================\n");
        process.stdout.write("Container started\n");
        process.stdout.write(`SERVER: ${minecraft.host}:${minecraft.port}\n`);
        process.stdout.write(`DEBUG: ${minecraft.host}:${minecraft.debugPort}\n`);
        process.stdout.write("===============================\n\n");
        botFactory = new BotFactory(minecraft.host, minecraft.port);
        // } finally {
        //     await waitMs(1000000);
        // }
    }, 120_000);

    afterAll(async () => {
        await minecraft?.stop();
    });

    test("server accepts a player", async () => {
        const bot = await botFactory.createBot();
        try {
            expect(bot.entity).toBeDefined();
            expect(bot.entity.position.x).toEqual(expect.any(Number));
            expect(bot.entity.position.y).toEqual(expect.any(Number));
            expect(() => bot!.chat("SMOKE_TEST")).not.toThrow();
            expect(bot.player).toBeDefined();
            expect(bot.entity).toBeDefined();
        } finally {
            await bot.disconnect();
        }
    });

    test("player can move", async () => {
        const bot = await botFactory.createBot();
        try {
            bot.setControlState("forward", true);
            await waitMs(1000);
            bot.setControlState("forward", false);

            expect(bot.entity.position.x).not.toEqual(0);
            expect(bot.entity.position.y).not.toEqual(0);
        } finally {
            await bot.disconnect();
        }
    });

    test("GriefPrevention plugin is loaded", async () => {
        const bot = await botFactory.createBot();

        try {
            const response = new Promise<string>((resolve, reject) => {
                const timeout = setTimeout(
                        () => reject(new Error("Plugin command timed out")),
                        5000
                );

                bot.on("message", (message) => {
                    const text = message.toString();

                    if (text.includes("GriefPrevention")) {
                        clearTimeout(timeout);
                        resolve(text);
                    }
                });
            });
            bot.chat("/plugins");
            expect(await response).toContain("GriefPrevention");
        } finally {
            await bot.disconnect();
        }
    });

    test('players can break unclaimed blocks', async () => {
        const owner = await botFactory.createBot();
        const intruder = await botFactory.createBot();

        try {
            await waitMs(2000);
            const target = owner.blockAt(owner.entity.position.offset(2, -1, 2));
            expect(target).toBeDefined();
            const originalPosition = target!.position.clone();
            await waitMs(2000);

            intruder._client.write("block_dig", {
                status: 0,
                location: {
                    x: originalPosition.x,
                    y: originalPosition.y,
                    z: originalPosition.z,
                },
                face: 1,
            });
            await waitMs(2000);

            const remainingBlock = intruder.blockAt(originalPosition);
            expect(remainingBlock?.name).toBe(target!.name);
        } finally {
            await owner.disconnect();
            await intruder.disconnect();
        }
    }, 20_000);

    test("players cannot break claimed blocks", async () => {
        const owner = await botFactory.createBot();
        const intruder = await botFactory.createBot();

        try {
            owner.chat("/kit claim");
            await waitMs(1000);
            owner.chat("/claim");
            await waitMs(1000);
            const target = owner.blockAt(owner.entity.position.offset(2, -1, 2));
            expect(target).toBeDefined();
            expect(target!.name).not.toBe("air");
            const originalPosition = target!.position.clone();

            intruder._client.write("block_dig", {
                status: 0,
                location: {
                    x: originalPosition.x,
                    y: originalPosition.y,
                    z: originalPosition.z,
                },
                face: 1,
            });
            await waitMs(1000);

            const remainingBlock = intruder.blockAt(originalPosition);
            expect(remainingBlock?.name).not.toBe('air');
        } finally {
            await owner.disconnect();
            await intruder.disconnect();
        }
    }, 20_000);
});