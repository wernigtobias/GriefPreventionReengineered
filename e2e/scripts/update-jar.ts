import {exec} from "node:child_process";
import {promisify} from "node:util";
import {copyFileSync} from "node:fs";

const execAsync = promisify(exec);

console.log("Copying JAR...");

const {stdout, stderr} = await execAsync("cd ../ && ./mvnw package -q -Dmaven.compiler.compilerArgs=-Werror");
console.log(stdout);
console.log(stderr);

copyFileSync("../target/GriefPrevention.jar", "./containers/GriefPrevention.jar");

console.log(new Date());