// Standalone verification script for ClubToken + CampusMemo (run with: npx hardhat run scripts/test_local.js)
const hre = require("hardhat");
const { ethers } = hre;

const e18 = (n) => ethers.parseEther(String(n));
let passed = 0, failed = 0;
function check(name, cond) {
  if (cond) { passed++; console.log(`  PASS  ${name}`); }
  else { failed++; console.log(`  FAIL  ${name}`); }
}
async function expectRevert(name, promise) {
  try { await promise; check(name + " (reverts)", false); }
  catch { check(name + " (reverts)", true); }
}

async function main() {
  const [owner, alice, bob] = await ethers.getSigners();
  const URI = "https://example.com/campus-memo.json";

  console.log("== ClubToken ==");
  const ClubToken = await ethers.getContractFactory("ClubToken");
  const token = await ClubToken.deploy();
  check("1000 CPT minted to deployer at deployment",
    (await token.balanceOf(owner.address)) === e18(1000) && (await token.totalSupply()) === e18(1000));
  check("name/symbol", (await token.name()) === "Club Points Token" && (await token.symbol()) === "CPT");

  await token.distribute(alice.address, e18(500));
  check("owner distribute() mints 500 CPT to Alice", (await token.balanceOf(alice.address)) === e18(500));
  await expectRevert("non-owner cannot distribute", token.connect(alice).distribute(bob.address, e18(1)));

  console.log("== CampusMemo deployment ==");
  const CampusMemo = await ethers.getContractFactory("CampusMemo");
  const memo = await CampusMemo.deploy(await token.getAddress());
  await token.setNftContract(await memo.getAddress());
  check("mintRefund unauthorized caller reverts",
    await (async () => { try { await token.mintRefund(alice.address, 1); return false; } catch { return true; } })());

  console.log("== mintNFT: 100 CPT per NFT, max supply 10 ==");
  await expectRevert("mint without approve reverts", memo.connect(alice).mintNFT(URI));
  await token.connect(alice).approve(await memo.getAddress(), e18(100));
  await memo.connect(alice).mintNFT(URI);
  check("Alice owns tokenId 0 with URI", (await memo.ownerOf(0)) === alice.address && (await memo.tokenURI(0)) === URI);
  check("100 CPT burnt from Alice", (await token.balanceOf(alice.address)) === e18(400));
  check("totalSupply of CPT decreased to 1400", (await token.totalSupply()) === e18(1400));

  // mint up to the cap: 1 minted + 8 more by Alice + 1 adminMint = 10
  await token.distribute(alice.address, e18(800)); // top up so Alice can afford 8 more
  await token.connect(alice).approve(await memo.getAddress(), e18(100) * 8n);
  for (let i = 0; i < 8; i++) await memo.connect(alice).mintNFT(URI);
  check("9 public mints done, next id = 9", (await memo.totalSupply()) === 9n);

  console.log("== Custom function 1: adminMint (free airdrop to winners) ==");
  await expectRevert("non-owner cannot adminMint", memo.connect(alice).adminMint(bob.address, URI));
  await memo.connect(owner).adminMint(bob.address, URI);
  check("owner adminMint free NFT to Bob (id 9)", (await memo.ownerOf(9)) === bob.address);
  check("Bob paid 0 CPT", (await token.balanceOf(bob.address)) === 0n);
  await expectRevert("11th mint reverts (max supply 10)", memo.connect(owner).adminMint(bob.address, URI));

  console.log("== Custom function 2: redeem (burn NFT -> 80 CPT refund) ==");
  await expectRevert("non-owner cannot redeem", memo.connect(bob).redeem(0));
  const before = await token.balanceOf(alice.address);
  await memo.connect(alice).redeem(0);
  check("NFT 0 burnt (ownerOf reverts)",
    await (async () => { try { await memo.ownerOf(0); return false; } catch { return true; } })());
  check("Alice refunded 80 CPT", (await token.balanceOf(alice.address)) === before + e18(80));
  check("total ever minted stays 10 (burn does not free a slot)", (await memo.totalSupply()) === 10n);
  check("tokenURI of burnt token reverts",
    await (async () => { try { await memo.tokenURI(0); return false; } catch { return true; } })());

  console.log(`\n${passed} passed, ${failed} failed`);
  process.exit(failed === 0 ? 0 : 1);
}

main().catch((e) => { console.error(e); process.exit(1); });
