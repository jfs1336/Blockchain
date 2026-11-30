"""Four-transaction Merkle tree and a two-block educational blockchain."""

import hashlib
import json
from dataclasses import dataclass


def sha(data):
    return hashlib.sha256(data).digest()


def merkle_tree(transactions):
    if not transactions:
        raise ValueError("A block needs at least one transaction")
    level = [sha(tx.encode("utf-8")) for tx in transactions]
    levels = [level]
    while len(level) > 1:
        pairs = level + level[-1:] if len(level) % 2 else level
        level = [sha(pairs[i] + pairs[i + 1]) for i in range(0, len(pairs), 2)]
        levels.append(level)
    return levels


def proof(levels, index):
    if not 0 <= index < len(levels[0]):
        raise IndexError(index)
    path = []
    for level in levels[:-1]:
        sibling = min(index ^ 1, len(level) - 1)
        path.append(("left" if index % 2 else "right", level[sibling]))
        index //= 2
    return path


def verify(transaction, path, expected_root):
    digest = sha(transaction.encode("utf-8"))
    for side, sibling in path:
        if side == "left":
            digest = sha(sibling + digest)
        elif side == "right":
            digest = sha(digest + sibling)
        else:
            return False
    return digest == expected_root


@dataclass(frozen=True)
class Block:
    height: int
    previous_hash: str
    transactions: tuple[str, ...]

    @property
    def root(self):
        return merkle_tree(self.transactions)[-1][0]

    @property
    def block_hash(self):
        header = [self.height, self.previous_hash, self.root.hex()]
        return sha(json.dumps(header, separators=(",", ":")).encode()).hex()


if __name__ == "__main__":
    genesis = Block(0, "00" * 32, ("Genesis block",))
    block = Block(1, genesis.block_hash, (
        "Alice transfers ₹500 to Bob.",
        "Bob transfers ₹200 to Charlie.",
        "Charlie transfers ₹100 to David.",
        "David transfers ₹50 to Alice.",
    ))
    levels = merkle_tree(block.transactions)
    for labels, level in zip((("H1", "H2", "H3", "H4"), ("H12", "H34"), ("Root",)), levels):
        for label, digest in zip(labels, level):
            print(label, digest.hex())
    path = proof(levels, 1)
    print("T2 verified:", verify(block.transactions[1], path, block.root))
    print("Altered T2 verified:", verify("Bob transfers ₹201 to Charlie.", path, block.root))
    print("Genesis hash:", genesis.block_hash)
    print("Block 1 previous hash:", block.previous_hash)
    print("Block 1 hash:", block.block_hash)
