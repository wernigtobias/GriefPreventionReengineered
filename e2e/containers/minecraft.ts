import {GenericContainer, type StartedTestContainer, Wait} from "testcontainers";

const IMAGE = "itzg/minecraft-server:2026.11.0-java25-jdk";
const MINECRAFT_PORT = 25565;
const DEBUG_PORT = 5005;

export class MinecraftContainer {
    private readonly container: GenericContainer;
    private startedContainer?: StartedTestContainer;

    constructor() {
        this.container = new GenericContainer(IMAGE)
                .withEnvironment({
                    EULA: "TRUE",
                    TYPE: "PAPER",
                    VERSION: "1.21.11",
                    MODE: "creative",
                    // World is always the same. It prevents flakiness.
                    LEVEL_SEED: "12345678",
                    OVERRIDE_SERVER_PROPERTIES: "TRUE",
                    CFG_BUKKIT_CONNECTION_THROTTLE: "-1",
                    ONLINE_MODE: "FALSE",
                    MAX_PLAYERS: "20",
                    UID: "0",
                    GID: "0",
                    // MODRINTH_PROJECTS: "viaversion",
                    JVM_OPTS: `-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:${DEBUG_PORT}`,
                })
                .withLogConsumer((stream) => {
                    stream.on("data", (line) => {
                        process.stdout.write(line);
                    });

                    stream.on("err", (line) => {
                        process.stderr.write(line);
                    });

                    stream.on("end", () => {
                        console.log("Minecraft container log stream ended");
                    });
                })
                .withCopyFilesToContainer([
                    {
                        source: "./containers/GriefPrevention.jar",
                        target: "/data/plugins/GriefPrevention.jar",
                    },
                    {
                        source: "./containers/bukkit.yml",
                        target: "/data/bukkit.yml",
                    },
                ])
                .withExposedPorts(MINECRAFT_PORT, DEBUG_PORT)
                .withWaitStrategy(
                        Wait.forLogMessage(/Done \([^)]+\)! For help, type "help"/, 1),
                )
                .withStartupTimeout(120_000);
    }

    public async start(): Promise<void> {
        this.startedContainer = await this.container.start();
    }

    public get host(): string {
        if (!this.startedContainer) {
            throw new Error("Minecraft container is not running");
        }

        return this.startedContainer.getHost();
    }

    public get port(): number {
        if (!this.startedContainer) {
            throw new Error("Minecraft container is not running");
        }

        return this.startedContainer.getMappedPort(MINECRAFT_PORT);
    }

    public get debugPort(): number {
        if (!this.startedContainer) {
            throw new Error("Minecraft container is not running");
        }

        return this.startedContainer.getMappedPort(DEBUG_PORT);
    }

    public async stop(): Promise<void> {
        if (this.startedContainer) {
            await this.startedContainer.stop();
            this.startedContainer = undefined;
        }
    }
}