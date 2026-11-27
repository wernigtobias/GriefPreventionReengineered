import mineflayer, {type Bot} from "mineflayer";
import {waitToConnect} from "./waiter.ts";
import {randomUuid} from "testcontainers";

export interface CustomBot extends Bot {
    disconnect: () => Promise<void>;
}

export class BotFactory {
    private readonly host: string;
    private readonly port: number;

    constructor(host: string, port: number) {
        this.host = host;
        this.port = port;
    }

    public async createBot(): Promise<CustomBot> {
        const bot = mineflayer.createBot({
            username: randomUuid(),
            host: this.host,
            port: this.port,
            auth: "offline",
        }) as CustomBot;
        connectDebugListeners(bot);

        await waitToConnect(bot);

        // We make end() async, so it is possible to wait for success
        bot.disconnect = () => new Promise<void>((resolve) => {
            bot.once("end", () => resolve());
            bot.end();
        });
        return bot;
    }
}

function connectDebugListeners(bot: mineflayer.Bot) {
    bot.on("login", () => console.log(`[${bot.username}] login`));
    bot.on("spawn", () => console.log(`[${bot.username}] spawn`));

    bot.on("kicked", (reason) => {
        console.log(`[${bot.username}] KICKED:`, reason);
    });

    bot.on("end", (reason) => {
        console.log(`[${bot.username}] END:`, reason);
    });

    bot.on("error", (error) => {
        console.log(`[${bot.username}] ERROR:`, error);
    });

    bot._client.on("disconnect", (packet) => {
        console.log(`[${bot.username}] DISCONNECT PACKET:`, packet);
    });
}