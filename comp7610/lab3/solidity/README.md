# COMP7610 Lab 3 — HKU Drone Club On-chain System

Club Points Token (CPT, ERC-20) + Campus-Memo commemorative NFT (ERC-721), deployed on Sepolia.

## Contracts

| File | Contract | Description |
|---|---|---|
| `contracts/ClubToken.sol` | `ClubToken` | ERC-20 "Club Points Token" (CPT). 1,000 CPT minted in one batch at deployment; `distribute()` is administrator-only; `mintRefund()` is callable only by the registered NFT contract. |
| `contracts/CampusMemo.sol` | `CampusMemo` | ERC-721 "Campus-Memo". Max supply 10; `mintNFT()` burns 100 CPT per NFT; custom functions `adminMint()` (free airdrop to competition winners, owner-only) and `redeem()` (burn own NFT for an 80% CPT refund). |

## Deployed on Sepolia (2026-10-09)

- ClubToken: `0xe46D3323B61080A78b0e64d6368660753D1e491E`
- CampusMemo: `0x14FfE92F6aBf3440E671c0225c45dF54e76C76C3`
- Deployer (club admin): `0x9E4b498De7F4f8BC43c91E014a43c947C2F69D38`
- NFT URI: `https://raw.githubusercontent.com/Bowen-mantou/hku-7610-assets/main/lab3/campus-memo.json`

## Local tests (19/19 passing)

```
npm install
npx hardhat compile
npx hardhat run scripts/test_local.js
```

The test script covers: initial supply, admin-only `distribute`, unauthorized `mintRefund` rejection, approve-before-mint, 100 CPT burnt per mint, 10-supply cap (11th mint reverts), `adminMint` access control and free mint, `redeem` ownership check, NFT burn, 80 CPT refund, and URI clearing.

## Deployment order

1. Deploy `ClubToken` (no constructor args).
2. Deploy `CampusMemo(clubTokenAddress)`.
3. Call `ClubToken.setNftContract(campusMemoAddress)` — required for `redeem()` refunds.
4. To mint: `ClubToken.approve(campusMemoAddress, 100e18)` then `CampusMemo.mintNFT(uri)`.
