from register_cpu import CPU
c = CPU()
c.execute('addi x1,x0,-1')
assert c.r[1] == 4294967295
c.execute('addi x0,x0,10')
assert c.r[0] == 0
c.execute('add x2,x1,x1')
assert c.r[2] == 4294967294
print('Instruction tests passed')
