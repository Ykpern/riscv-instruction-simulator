class CPU:

    def __init__(self):
        self.r = [0] * 32

    def execute(self, text):
        op, *args = text.replace(',', ' ').split()
        reg = lambda x: int(x[1:]) if x.startswith('x') and 0 <= int(x[1:]) < 32 else (_ for _ in ()).throw(ValueError('Invalid register'))
        d, a = (reg(args[0]), reg(args[1]))
        if op == 'addi':
            v = self.r[a] + int(args[2])
        elif op == 'add':
            v = self.r[a] + self.r[reg(args[2])]
        elif op == 'sub':
            v = self.r[a] - self.r[reg(args[2])]
        else:
            raise ValueError('Unsupported instruction')
        if d:
            self.r[d] = v & 4294967295
if __name__ == '__main__':
    c = CPU()
    for instr in ['addi x1,x0,10', 'addi x2,x0,3', 'sub x3,x1,x2']:
        c.execute(instr)
    print(c.r[:4])
