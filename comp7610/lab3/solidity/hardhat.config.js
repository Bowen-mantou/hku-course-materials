require("@nomicfoundation/hardhat-ethers");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: { version: "0.8.26", settings: { evmVersion: "cancun" } },
  networks: {
    hardhat: {},
  },
};
