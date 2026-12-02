#!/usr/bin/env python3
# Distributed under the MIT software license, see COPYING.
"""Feather-only regression test; run against freshly built native binaries.

Uses the functional framework's temporary datadirs, never an existing wallet.
Run: python3 test/functional/feather_regtest.py
"""
from decimal import Decimal

from test_framework.test_framework import RavenTestFramework
from test_framework.util import assert_equal, connect_nodes_bi, assert_raises_rpc_error


class FeatherRegtest(RavenTestFramework):
    def set_test_params(self):
        self.num_nodes = 2
        self.setup_clean_chain = True

    def run_test(self):
        sender, receiver = self.nodes
        genesis = "2da9161642c8b24424f1ae8fd7b14040ef954bff77d5ab52c0969a13902a1af2"
        for node in self.nodes:
            assert_equal(node.getblockchaininfo()["chain"], "regtest")
            assert_equal(node.getblockcount(), 0)
            assert_equal(node.getblockhash(0), genesis)
            assert_equal(node.getbalance(), 0)

        sender.generate(1)
        self.sync_all()
        assert_equal(sender.getwalletinfo()["immature_balance"], 10)
        assert_equal(sender.getbalance(), 0)
        address = receiver.getnewaddress()
        assert_raises_rpc_error(-4, "Insufficient funds",
                                sender.sendtoaddress, address, 1)

        receiver.generate(99)
        self.sync_all()
        assert_equal(sender.getbalance(), 0)
        receiver.generate(1)
        self.sync_all()
        assert_equal(sender.getbalance(), 10)

        txid = sender.sendtoaddress(address, Decimal("1.25"))
        self.sync_all()
        receiver.generate(1)
        self.sync_all()
        assert_equal(receiver.gettransaction(txid)["confirmations"], 1)
        assert_equal(receiver.getreceivedbyaddress(address), Decimal("1.25"))
        tip = sender.getbestblockhash()
        height = sender.getblockcount()
        balances = [node.getbalance() for node in self.nodes]

        self.stop_nodes()
        self.start_node(0)
        self.start_node(1)
        connect_nodes_bi(self.nodes, 0, 1)
        self.sync_all()
        for node, balance in zip(self.nodes, balances):
            assert_equal(node.getbestblockhash(), tip)
            assert_equal(node.getblockcount(), height)
            assert_equal(node.getbalance(), balance)
        assert_equal(self.nodes[1].getreceivedbyaddress(address), Decimal("1.25"))
        assert_equal(self.nodes[1].gettransaction(txid)["confirmations"], 1)


if __name__ == "__main__":
    FeatherRegtest().main()
